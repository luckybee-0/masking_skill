import sys
def pdf(content_lines,path):
    cs=("\n".join(content_lines)).encode('latin-1')
    objs=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
      b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >>",
      b"<< /Length %d >>\nstream\n"%len(cs)+cs+b"\nendstream",
      b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",b"<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman >>"]
    out=b"%PDF-1.4\n";offs=[]
    for i,o in enumerate(objs):
        offs.append(len(out));out+=b"%d 0 obj\n"%(i+1)+o+b"\nendobj\n"
    x=len(out);out+=b"xref\n0 %d\n0000000000 65535 f \n"%(len(objs)+1)
    for o in offs:out+=b"%010d 00000 n \n"%o
    out+=b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF"%(len(objs)+1,x)
    open(path,'wb').write(out)
L=[]
def row(y,pre,word,post,ops=""):
    L.append(f"BT /F1 14 Tf 40 {y} Td {ops} 0 g ({pre}) Tj 1 0 0 rg ({word}) Tj 0 g ({post}) Tj ET")
row(780,"a b c d e f g h i j k l m n o ","WORDONE"," tail text here","8 Tw")
row(740,"a b c d e f g h i j k l m n o ","WORDTWO"," tail text here","2 Tc")
row(700,"a b c d e f g h i j k l m n o ","WORDTRE"," tail text here","70 Tz 3 Tc 5 Tw")
row(660,"iiii llll .... WWWW MMMM 0000 ","WORDFOR"," tail iiii text","")
# TJ array with adjustments
L.append("BT /F1 14 Tf 40 620 Td 0 g [(a b c d e f g h i j) -800 (k l m n o ) 300] TJ 1 0 0 rg [(WORDFIV) -500] TJ 0 g (  tail text here) Tj ET")
L.append("BT /F1 14 Tf 40 580 Td 0 g [(Hello) 200 (world ) -150 (and ) 400 (some) -600 (more text ) 350 (here ) -900 (and) 500 ( there )] TJ 1 0 0 rg [(RE) 300 (DW) -250 (OR) 120 (DX)] TJ 0 g [( tail) -400 ( text)] TJ ET")
L.append("BT /F1 14 Tf 40 540 Td 0 g [(Hello) -1500 (world ) 1200 (and ) -2500 (some) 900 (more text ) -1800 (here )] TJ 1 0 0 rg [(AB) -2000 (CD) 1500 (EF)] TJ 0 g [( tail) -400 ( text)] TJ ET")
L.append("BT /F2 14 Tf 1 0 0.2 1 40 500 Tm 0 g (Slanted shear text before ) Tj 1 0 0 rg (WORDSIX) Tj 0 g ( tail text) Tj ET")
L.append("q 0.8 0 0 0.8 20 0 cm BT /F1 14 Tf 40 460 Td 0 g (Scaled by cm before the ) Tj 1 0 0 rg (WORDSEV) Tj 0 g ( tail text) Tj ET Q")
pdf(L,'raw.pdf')
