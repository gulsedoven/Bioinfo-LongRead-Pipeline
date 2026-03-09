nextflow.enable.dsl=2

params.input = "barcode77.fastq"
params.outdir = "results"

process RUN_NANOPLOT {
    publishDir "${params.outdir}/nanoplot", mode: 'copy'
    input: path fastq_file
    output: path "*"
    script: "NanoPlot --fastq ${fastq_file} -o ."
}

process ANALYZE_READS {
    input: 
    path fastq_file
    path script_file // Scripti dosya olarak veriyoruz ki bulabilsin

    output: path "read_stats.csv"

    script: "python ${script_file} ${fastq_file} read_stats.csv"
}

process GENERATE_PLOTS {
    publishDir "${params.outdir}", mode: 'copy'
    input: 
    path stats_csv
    path script_file // Scripti dosya olarak veriyoruz

    output: path "plots/*"

    script: "python ${script_file} ${stats_csv}"
}

workflow {
    fastq_input = file(params.input)
    
    RUN_NANOPLOT(fastq_input)
    
    // Script yollarını belirtiyoruz
    analyze_script = file("analyze_reads.py")
    plot_script = file("visualize_results.py")

    stats_csv = ANALYZE_READS(fastq_input, analyze_script)
    GENERATE_PLOTS(stats_csv, plot_script)
}