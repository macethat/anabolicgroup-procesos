UPDATE products
SET name='Androlic 25 mg - Mesterolona',
    slug='androlic-25-mg-mesterolona',
    excerpt='Definición + Dureza',
    description='<p><strong>Androlic 25 mg</strong> de Landerlan: mesterolona en tabletas orales de 25 mg (20 comprimidos), derivado de DHT que no aromatiza ni se convierte en estrógeno. Se usa para dureza muscular, definición y soporte de libido; no produce retención hídrica.</p>'
WHERE code='LAN-VOL-001';
SELECT code, name, slug, excerpt, price, is_published FROM products WHERE code='LAN-VOL-001';
