// Fastest phone normalizer: messy international numbers -> E.164 or INVALID.
// Reads the one file in /input, writes /output/<same id>.out, one line each.
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

// calling code -> [has trunk 0, allowed national lengths]
const TABLE: Record<string, [number, number[]]> = {
  '1': [0, [10]], '20': [1, [8, 9, 10]], '27': [1, [9]], '30': [0, [10]],
  '31': [1, [9]], '32': [1, [8, 9]], '33': [1, [9]], '34': [0, [9]],
  '39': [0, [6, 7, 8, 9, 10, 11]], '40': [1, [9]], '41': [1, [9]],
  '44': [1, [9, 10]], '45': [0, [8]], '46': [1, [7, 8, 9]], '47': [0, [8]],
  '48': [0, [9]], '49': [1, [6, 7, 8, 9, 10, 11]], '51': [1, [8, 9]],
  '52': [0, [10]], '55': [1, [10, 11]], '56': [0, [9]], '60': [1, [8, 9, 10]],
  '61': [1, [9]], '64': [1, [8, 9, 10]], '65': [0, [8]], '66': [1, [8, 9]],
  '81': [1, [9, 10]], '82': [1, [8, 9, 10]], '84': [1, [9, 10]],
  '86': [1, [10, 11]], '90': [1, [10]], '91': [1, [10]], '92': [1, [9, 10]],
  '94': [1, [9]], '212': [1, [9]], '234': [1, [8, 10]], '254': [1, [9]],
  '351': [0, [9]], '353': [1, [7, 8, 9]], '380': [1, [9]], '420': [0, [9]],
  '852': [0, [8]], '886': [1, [8, 9]], '966': [1, [9]], '971': [1, [8, 9]],
  '972': [1, [8, 9]],
};
const EXT = /^(?:x|extension|ext\.?|#)[ \t]*[0-9]{1,6}[ \t]*$/i;
// length sets as bit masks for the hot path
const MASK: Record<string, number> = {};
for (const code in TABLE) {
  let m = 0;
  for (const len of TABLE[code][1]) m |= 1 << len;
  MASK[code] = m;
}

function normalize(line: string): string {
  // 1. extension tail
  let end = line.length;
  for (let i = 0; i < line.length; i++) {
    const c = line.charCodeAt(i);
    if ((c >= 65 && c <= 90) || (c >= 97 && c <= 122) || c === 35) {
      if (!EXT.test(line.slice(i))) return 'INVALID';
      end = i;
      break;
    }
  }
  // 2. characters: digits, one leading +, noise
  let digits = '';
  let plus = false;
  for (let i = 0; i < end; i++) {
    const c = line.charCodeAt(i);
    if (c >= 48 && c <= 57) digits += line[i];
    else if (c === 43) { // +
      if (plus || digits.length > 0) return 'INVALID';
      plus = true;
    } else if (c === 32 || c === 9 || c === 45 || c === 46 || c === 47 ||
               c === 40 || c === 41) {
      // noise: space tab - . / ( )
    } else return 'INVALID';
  }
  if (digits.length === 0) return 'INVALID';
  // 3. international prefix
  if (!plus) {
    if (digits.startsWith('00')) digits = digits.slice(2);
    else if (digits.startsWith('011')) digits = digits.slice(3);
    else if (digits[0] === '0') return 'INVALID';
    else if (digits.length === 10 && digits[0] >= '2') return '+1' + digits;
  }
  // 4. calling code (no code is a prefix of another)
  let code = '';
  if (digits[0] === '1') code = '1';
  else if (TABLE[digits.slice(0, 2)]) code = digits.slice(0, 2);
  else if (TABLE[digits.slice(0, 3)]) code = digits.slice(0, 3);
  else return 'INVALID';
  const trunk = TABLE[code][0];
  let national = digits.slice(code.length);
  // 5. trunk prefix
  if (trunk && national[0] === '0') national = national.slice(1);
  // 6. national number
  if (!((MASK[code] >> national.length) & 1)) return 'INVALID';
  if (code === '1') {
    if (national[0] < '2') return 'INVALID';
  } else if (code !== '39' && national[0] === '0') return 'INVALID';
  // 7. answer
  return '+' + code + national;
}

const inDir = process.env.MAKEFUN_INPUT_DIR ?? '/input';
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const name = readdirSync(inDir)[0];
const text = readFileSync(join(inDir, name), 'utf8');
const lines = text.length === 0 ? [] : text.split('\n');
if (lines.length && lines[lines.length - 1] === '') lines.pop();
const out = new Array<string>(lines.length);
for (let i = 0; i < lines.length; i++) {
  let line = lines[i];
  if (line.endsWith('\r')) line = line.slice(0, -1);
  out[i] = normalize(line);
}
mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, name.replace(/\.in$/, '.out')),
  out.length ? out.join('\n') + '\n' : '');
