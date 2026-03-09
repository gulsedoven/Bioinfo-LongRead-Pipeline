import pandas as pd     # Veri tablolarını (CSV gibi) okumak ve analiz etmek için kullanılır.
import matplotlib.pyplot as plt # Grafiklerin çizildiği ana kağıttır.
import seaborn as sns   # Grafikleri güzelleştiren ve istatistiksel öğeler ekleyen araçtır.
import sys
from pathlib import Path

def print_detailed_stats(df):
    """Profesör Kılıç'ın istediği özet istatistikleri (Mean, Median) hesaplar."""
    print("\n" + "="*45)
    print(" KEY SUMMARY STATISTICS (NGS QC)")
    print("="*45)
    for col in ['Length', 'GC_Percent', 'Mean_Quality']:
        print(f"\nMetric: {col}")
        # .mean() -> Ortalama | .median() -> Ortanca | .std() -> Standart Sapma
        print(f"  Mean:   {df[col].mean():.2f}")
        print(f"  Median: {df[col].median():.2f}") 
        print(f"  Std Dev:{df[col].std():.2f}")
    print("="*45)

def generate_plots(csv_file, output_dir="plots"):
    """CSV dosyasını okur, grafikleri çizer ve istatistikleri basar."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    try:
        # pd.read_csv: CSV dosyasını 'df' (DataFrame) dediğimiz bir tabloya yükler.
        df = pd.read_csv(csv_file)
        
        #  İstatistikleri burada çağırıyoruz ekrana yazılması için. 
        print_detailed_stats(df)
        
        # Grafik stilini ayarlıyoruz.
        sns.set_theme(style="whitegrid")
        plt.rcParams['figure.figsize'] = (10, 6)

        # GC Content Dağılımı (Histogram)
        plt.figure()
        sns.histplot(df['GC_Percent'], kde=True, color='green')
        plt.title('Distribution of GC Content (%)')
        plt.savefig(f"{output_dir}/gc_distribution.png")
        plt.close()

        # Read Length Dağılımı (Log-scale: Çok geniş aralıktaki sayıları sıkıştırıp görmemizi sağlar)
        plt.figure()
        sns.histplot(df['Length'], kde=True, color='blue', log_scale=True)
        plt.title('Distribution of Read Lengths (Log Scale)')
        plt.savefig(f"{output_dir}/length_distribution.png")
        plt.close()

        # Quality Score 
        plt.figure()
        sns.boxplot(x=df['Mean_Quality'], color='orange')
        plt.title('Distribution of Mean Quality Scores')
        plt.savefig(f"{output_dir}/quality_distribution.png")
        plt.close()

        print(f"\n Visualization complete! Plots saved in: '{output_dir}/'")

    except Exception as e:
        print(f" Visualization Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='Automated Visualization Tool')
    parser.add_argument('csv_input', help='Input CSV file path')
    args = parser.parse_args()
    
    generate_plots(args.csv_input)