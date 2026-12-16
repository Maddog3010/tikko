// Die Tikko-Bulldogge mit vier Stimmungen: schlaf, wach, knurrt, froh
let nr = 0;
// Schmuck der Jahreszeit: wird von der Oberfläche gesetzt (muetze, schal, blume, brille, blatt)
export const schmuck = { art: null };
const ZUBEHOER = {
  muetze: '<path d="M88 78C84 44 112 12 156 10C186 9 206 22 214 44C228 50 226 64 222 78C186 64 124 64 88 78Z" fill="#D5121C" stroke="#8E0E18" stroke-width="3" stroke-linejoin="round"/><path d="M78 70C122 54 182 54 228 70L230 92C186 76 122 76 76 92Z" fill="#fff" stroke="#CBD0D9" stroke-width="3" stroke-linejoin="round"/><circle cx="222" cy="46" r="17" fill="#fff" stroke="#CBD0D9" stroke-width="3"/>',
  schal: '<path d="M66 222Q150 274 234 222L242 244Q150 298 58 244Z" fill="#2B6CFF" stroke="#1C3FA0" stroke-width="3" stroke-linejoin="round"/><path d="M96 240l8 -20M130 254l5 -22M166 254l-5 -22M200 240l-8 -20" stroke="#fff" stroke-width="9" stroke-linecap="round"/><path d="M196 252l24 -6 8 40 -26 4z" fill="#2B6CFF" stroke="#1C3FA0" stroke-width="3" stroke-linejoin="round"/><path d="M203 272l22 -4M205 281l22 -4" stroke="#fff" stroke-width="5" stroke-linecap="round"/>',
  blume: '<g transform="translate(66 66)">' + [0, 72, 144, 216, 288].map(a => `<ellipse cx="0" cy="-15" rx="9.5" ry="13" fill="#FF7FB5" stroke="#D2457F" stroke-width="2" transform="rotate(${a})"/>`).join('') + '<circle r="8" fill="#FFD84A" stroke="#D4A51B" stroke-width="2"/></g>',
  brille: '<path d="M144 128h12" stroke="#111216" stroke-width="7" stroke-linecap="round"/><path d="M82 124L66 112M218 124L234 112" stroke="#111216" stroke-width="7" stroke-linecap="round"/><rect x="80" y="106" width="66" height="44" rx="17" fill="#111216" stroke="#3A3D46" stroke-width="3"/><rect x="154" y="106" width="66" height="44" rx="17" fill="#111216" stroke="#3A3D46" stroke-width="3"/><path d="M92 118q8 -6 20 -4M166 118q8 -6 20 -4" stroke="#8FB4FF" stroke-width="5" stroke-linecap="round" fill="none"/>',
  blatt: '<g transform="rotate(-24 150 36)"><path d="M150 54C118 46 110 18 126 4C146 8 160 24 150 54Z" fill="#F08A24" stroke="#B3560E" stroke-width="2.5" stroke-linejoin="round"/><path d="M150 54C150 40 142 24 128 10" stroke="#B3560E" stroke-width="2.5" fill="none" stroke-linecap="round"/></g>',
};
export function hund(art, groesse, klasse = '') {
  const id = 'h' + (++nr), dreh = { schlaf: 8, wach: 0, knurrt: -6, froh: -12 }[art];
  const augen = {
    schlaf: '<g fill="none" stroke="#F4F5F7" stroke-width="6" stroke-linecap="round"><path d="M96 130q16 13 32 0M172 130q16 13 32 0"/></g>',
    wach: '<g class="blinzel">' + [111, 189].map(x => `<circle cx="${x}" cy="126" r="16" fill="#fff"/><circle cx="${x}" cy="128" r="10.5" fill="#7A3E18"/><circle cx="${x}" cy="128" r="5.5" fill="#111"/><circle cx="${x + 4}" cy="123" r="3.4" fill="#fff"/>`).join('') + '</g>',
    knurrt: '<path d="M90 118L131 133Q126 148 110 146Q93 142 90 118Z" fill="#fff"/><path d="M210 118L169 133Q174 148 190 146Q207 142 210 118Z" fill="#fff"/><circle cx="113" cy="135" r="8" fill="#F5222F"/><circle cx="187" cy="135" r="8" fill="#F5222F"/><circle cx="113" cy="135" r="3.4"/><circle cx="187" cy="135" r="3.4"/>',
    froh: '<g fill="none" stroke="#F4F5F7" stroke-width="7.5" stroke-linecap="round"><path d="M94 134q17 -24 34 0M172 134q17 -24 34 0"/></g>',
  }[art];
  const braue = {
    knurrt: '<path d="M84 98L134 116L130 127L88 112Z M216 98L166 116L170 127L212 112Z" fill="#F4F5F7"/>',
    wach: '<path d="M98 98q14-9 27 1M175 99q13-10 27-1" stroke="#F4F5F7" stroke-width="7" stroke-linecap="round" fill="none"/>',
    froh: '<path d="M96 99q15-13 29-3M175 96q14-10 29 3" stroke="#F4F5F7" stroke-width="7" stroke-linecap="round" fill="none"/>', schlaf: '',
  }[art];
  const kinn = {
    froh: '<path d="M116 200Q150 256 184 200Z" fill="#5A0B14"/><path d="M133 214Q134 250 150 250Q166 250 167 214Q150 206 133 214Z" fill="#FF6B86"/><path d="M150 214v22" stroke="#D9486A" stroke-width="3"/>',
    knurrt: '<path d="M106 205Q150 240 194 205L190 226Q150 250 110 226Z" fill="#3A0A10"/><path d="M118 212l7 -2 6 4 7-1 6 3h12l6-3 7 1 6-4 7 2-5 13q-27 11-54 0z" fill="#F4F5F7"/>',
  }[art] || '<path d="M120 206Q150 238 180 206L176 224Q150 240 124 224Z" fill="#A4A8B2"/>';
  const zahn = art === 'knurrt' ? '<path d="M119 213l7 -24 9 25zM181 213l-7 -24 -9 25z" fill="#fff" stroke="#9599A3" stroke-width="1.5"/>' : '';
  const ohr = (a, b) => `<g transform="rotate(${dreh} 84 84)"><path d="M92 66C66 42 34 46 20 72C10 96 20 130 42 146C50 120 60 104 84 98Z" fill="${a}"/>${b ? `<path d="M76 72C58 60 42 64 34 80C30 96 34 112 42 122C48 104 58 92 76 86Z" fill="${b}"/>` : ''}</g>`;
  const form = (a, b, k) => `${ohr(a, b)}<g transform="translate(300 0) scale(-1 1)">${ohr(a, b)}</g><path d="M150 44C104 44 70 70 64 118C58 162 72 208 106 230C126 242 174 242 194 230C228 208 242 162 236 118C230 70 196 44 150 44Z" fill="${k}"/>`;
  const dorn = [[84, 250], [110, 260], [190, 260], [216, 250]].map(([x, y]) => `<path d="M${x - 9} ${y}L${x} ${y + 23}L${x + 9} ${y}Z" fill="#E3E5EA"/>`).join('');
  return `<svg class="hund ${art} ${klasse}" width="${groesse}" height="${groesse}" viewBox="0 0 300 300" aria-hidden="true"><defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6A6F7B"/><stop offset="1" stop-color="#2A2C33"/></linearGradient></defs>
<path d="M78 222Q150 268 222 222L228 246Q150 290 72 246Z" fill="#D5121C"/><path d="M76 238Q150 280 224 238" fill="none" stroke="#FF5A63" stroke-width="3"/>${dorn}<path d="M150 246l20 11v22l-20 12l-20-12v-22z" fill="#111216" stroke="#F5222F" stroke-width="4"/><path d="M150 254l12 10h-3v12h-18v-12h-3z" fill="#fff"/>
<g stroke="#F4F5F7" stroke-width="9" stroke-linejoin="round">${form('#F4F5F7', '', '#F4F5F7')}</g>${form('#202228', '#6A1A22', `url(#${id})`)}
<path d="M150 46C136 70 134 104 138 146H162C166 104 164 70 150 46Z" fill="#EEF0F3"/><ellipse cx="110" cy="128" rx="29" ry="25" fill="#1E2026"/><ellipse cx="190" cy="128" rx="29" ry="25" fill="#1E2026"/>${braue}${augen}${kinn}
<path d="M150 158C120 148 88 164 84 192C82 216 112 226 132 216Q144 210 150 200Q156 210 168 216C188 226 218 216 216 192C212 164 180 148 150 158Z" fill="#E6E8EC"/><path d="M150 176V200Q144 211 131 216M150 200Q156 211 169 216" fill="none" stroke="#5C606A" stroke-width="4" stroke-linecap="round"/><g fill="#8A8F99"><circle cx="104" cy="190" r="2.6"/><circle cx="113" cy="199" r="2.6"/><circle cx="117" cy="186" r="2.6"/><circle cx="196" cy="190" r="2.6"/><circle cx="187" cy="199" r="2.6"/><circle cx="183" cy="186" r="2.6"/></g>${zahn}
<path d="M125 156C127 144 139 141 150 141S173 144 175 156C176 168 160 178 150 178S124 168 125 156Z" fill="#0B0C0E"/><path d="M135 151q8-5 17-4" stroke="#7A7F8A" stroke-width="4" stroke-linecap="round" fill="none"/>${ZUBEHOER[schmuck.art] || ''}</svg>`;
}
