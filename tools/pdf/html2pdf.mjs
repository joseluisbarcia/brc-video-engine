// Uso: node tools/pdf/html2pdf.mjs <entrada.html> "<salida.pdf>"   (A4, con fondos)
import {chromium} from 'playwright';
import path from 'node:path';
const [,, inp, out] = process.argv;
const b = await chromium.launch({executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome'});
const p = await b.newPage();
await p.goto('file://' + path.resolve(inp)); await p.waitForTimeout(400);
await p.pdf({path: out, format: 'A4', printBackground: true}); await b.close();
