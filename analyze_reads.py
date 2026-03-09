import sys #sys.argv Kodunu terminalden çalıştırırken yanına yazdığın dosyaları okumaya yarar.
#sys.exit() 0 ve 1 olmak üzere iki anlama gelir. 0 kodun çalıştığını gösterirken, 1 bir hataya rastlandığının uyarısını verir.
import csv #Haberleşme köprüsü görevi görür, dosya formatıdır, virgülle ayrılmış değerler içerir.
import argparse # Komut satırı üzerinden parametre yönetimi için.
from pathlib import Path
from Bio import SeqIO

def calculate_gc_content(sequence):
    """
    DNA dizisindeki GC (Guanin-Sitozin) yüzdesini hesaplar.
    """
    if not sequence:
        return 0.0
    sequence_str = str(sequence).upper()
    #G ve C baz oranını hesaplıyoruz. 
    gc_count = sequence_str.count('G') + sequence_str.count('C')
    return round((gc_count / len(sequence_str)) * 100, 2)

def analyze_fastq_file(fastq_file, output_csv):
    """
    FASTQ dosyasını O(1) bellek karmaşıklığı ile analiz eder.
    Dosyayı belleğe yüklemek yerine satır satır işleyerek (streaming) RAM kullanımını sabit tutar.
    """
    input_path = Path(fastq_file)
    output_path = Path(output_csv)

    # Giriş dosyasının varlığını ve çıkış yolunun yazılabilirliğini denetliyoruz.
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {fastq_file}")
    
    try:
        # Çıkış klasörü yoksa oluşturuyoruz ve yazma iznini kontrol ediyoruz.
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'a'): pass 
    except Exception:
        raise IOError(f"Output path is not writable: {output_csv}")

    # Veriyi listelerde biriktirmek yerine sadece toplamları tutarak bellek tasarrufu sağlıyoruz. 
    metrics = {
        'count': 0, 'skipped': 0,
        'len':  {'sum': 0, 'min': float('inf'), 'max': 0},
        'gc':   {'sum': 0, 'min': float('inf'), 'max': 0},
        'qual': {'sum': 0, 'min': float('inf'), 'max': 0}
    }

    try:
        with open(output_path, 'w', newline='') as csvfile:
            fieldnames = ['Read_ID', 'Length', 'GC_Percent', 'Mean_Quality']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            print(f" Processing: {fastq_file}")

            # SeqIO.parse ile veriyi parça parça okuyoruz (Bunu kullanmamızın sebebi büyük NGS parçalarında hatalar oluşabilmesi).
            for record in SeqIO.parse(fastq_file, "fastq"):
                # Cihazın her bir bazı ne kadar doğru okuduğunun logaritmik gösterimini sağlıyoruz.
                quality_list = record.letter_annotations.get("phred_quality", [])
                
                # Veri kaybını önlemek adına, hatalı veya boş kayıtları ayıklıyoruz.
                if not record.seq or not quality_list:
                    metrics['skipped'] += 1
                    continue
                
                # Her bir okuma için uzunluk, GC ve ortalama kalite skorunu buluyoruz.
                current_length = len(record.seq)
                current_gc = calculate_gc_content(record.seq)
                current_quality = round(sum(quality_list) / len(quality_list), 2)

                # Analiz edilen her satırı anında CSV dosyasına yazıyoruz.
                writer.writerow({
                    'Read_ID': record.id, 
                    'Length': current_length, 
                    'GC_Percent': current_gc, 
                    'Mean_Quality': current_quality
                })

                # Minimum, maksimum ve toplam değerleri güncelliyoruz.
                metrics['count'] += 1
                metrics['len']['sum'] += current_length
                metrics['len']['min'] = min(metrics['len']['min'], current_length)
                metrics['len']['max'] = max(metrics['len']['max'], current_length)
                
                metrics['gc']['sum'] += current_gc
                metrics['gc']['min'] = min(metrics['gc']['min'], current_gc)
                metrics['gc']['max'] = max(metrics['gc']['max'], current_gc)
                
                metrics['qual']['sum'] += current_quality
                metrics['qual']['min'] = min(metrics['qual']['min'], current_quality)
                metrics['qual']['max'] = max(metrics['qual']['max'], current_quality)

        if metrics['count'] == 0:
            raise ValueError("No valid records found in the FASTQ file.")

        return metrics

    except Exception as e:
        # Hata yakalama yapıyoruz.
        raise RuntimeError(f"Analysis failed: {e}")

def print_summary(metrics):
    """Analiz sonuçlarını bir NGS QC raporu olarak ekrana basar."""
    print("\n" + "="*55)
    print(" READ ANALYSIS REPORT (NGS QC SUMMARY)")
    print("="*55)
    print(f"Valid Reads: {metrics['count']} | Skipped: {metrics['skipped']}")
    print(f"\nMetric         | Mean     | Min      | Max")
    print(f"---------------|----------|----------|----------")
    for key, name in [('len', 'Length (bp)'), ('gc', 'GC %'), ('qual', 'Quality')]:
        # Ortalama değerleri hesaplayıp tablo formatına getiriyoruz.
        average = metrics[key]['sum'] / metrics['count']
        print(f"{name:<15}| {average:<9.2f}| {metrics[key]['min']:<9}| {metrics[key]['max']:<9}")
    print("="*55 + "\n")

def main():
    # Programı terminalden çalıştırırken dosya isimlerini yazmamızı sağlar.
    parser = argparse.ArgumentParser(description='FASTQ Analiz Aracı')
    
    # Kullanıcıdan giriş ve çıkış dosyalarını istiyoruz.
    parser.add_argument('input', help='Okunacak FASTQ dosyasının yolu')
    parser.add_argument('output', help='Kaydedilecek CSV dosyasının yolu')
    
    # Yazılan bu yolları 'args' değişkenine koyuyoruz.
    args = parser.parse_args()

    try:
        # Fonksiyonu terminalden gelen dosya yollarıyla çağırıyoruz.
        results = analyze_fastq_file(args.input, args.output)
        
        # Sonuçları ekrana tablo olarak basıyoruz.
        print_summary(results)
        
    except Exception as e:
        # Bir hata oluştuğunda kapannmak yerine hata mesajı oluşturuyoruz.
        print(f" Bir hata oluştu: {e}")
        sys.exit(1) 

# Bu satır dosya başka bir yerden çağrıldığında değil,sadece doğrudan çalıştırıldığında main() fonksiyonunun başlamasını sağlar.
if __name__ == "__main__":
    main()