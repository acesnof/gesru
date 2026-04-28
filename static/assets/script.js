function exportToPDF() {
    // Obtém os elementos da página
    const content = document.getElementById('content');
    const inputs = content.querySelectorAll('input');

    // Configurações do PDF
    const { jsPDF } = window.jspdf;
    const pdf = new jsPDF();

    // Captura o conteúdo da div
    html2canvas(content).then((canvas) => {
        // Adiciona o canvas ao PDF
        const imgData = canvas.toDataURL('image/png');
        pdf.addImage(imgData, 'PNG', 0, 0);

        // Adiciona os campos editáveis ao PDF
        inputs.forEach((input, index) => {
            const { value, type } = input;
            const { left, top, width, height } = input.getBoundingClientRect();

            // Define as coordenadas e tamanho dos campos no PDF
            const fieldWidth = pdf.internal.pageSize.getWidth();
            const fieldHeight = pdf.internal.pageSize.getHeight();
            const x = (left / canvas.width) * fieldWidth;
            const y = (top / canvas.height) * fieldHeight;
            const fieldWidthInPDF = (width / canvas.width) * fieldWidth;
            const fieldHeightInPDF = (height / canvas.height) * fieldHeight;

            pdf.text(value, x, y + fieldHeightInPDF - 5);

            // Adiciona um campo de texto no PDF
            pdf.rect(x, y, fieldWidthInPDF, fieldHeightInPDF, 'F');
            pdf.text(value, x + 2, y + fieldHeightInPDF - 2);
        });

        // Salva o PDF
        pdf.save("document.pdf");
    });
}