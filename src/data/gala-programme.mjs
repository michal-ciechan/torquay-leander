// The club's annual gala programme, as sent by Dom (2 Dec 2026). Each gala sits under the month
// it starts in; `when` is the label shown beside it. `club: true` marks our own galas, `href` links
// to a page on this site. Galas without a month (the Arena Leagues) are listed as season-long.
export const galaProgramme = [
  { name: 'Devon County 100 IM', when: 'Jan', month: 1 },
  { name: 'Devon County Interclub', when: 'Jan', month: 1 },
  { name: 'Devon County Championships', when: 'Jan–Feb', month: 1, href: 'competitions/devon-times/' },
  { name: 'Devon County Relays', when: 'Jan–Feb', month: 1 },
  { name: 'East Devon Mini League (3 rounds)', when: 'Feb–Mar', month: 2 },
  { name: 'Last Chance Regional Qualifier', when: 'Mar', month: 3 },
  { name: 'Swansea Meet (Level 1)', when: 'Mar', month: 3 },
  { name: 'Okehampton Easter Meet', when: 'Apr', month: 4 },
  { name: 'South West Regional Championships', when: 'Apr–May', month: 4, href: 'competitions/regional-times/' },
  { name: 'William Shield Gala', when: 'May', month: 5 },
  { name: 'Exeter Spring Splash', when: 'May', month: 5 },
  { name: 'Torquay Leander Ribbon Gala', when: 'May', month: 5, club: true, href: 'competitions/ribbon-gala/' },
  { name: 'Devon Developments', when: 'Jun', month: 6 },
  { name: 'Devon County Sprints', when: 'Jun', month: 6 },
  { name: 'Scott Ormsby Gala', when: 'Jul', month: 7 },
  { name: 'City of Bristol Summer Festival', when: 'Jul', month: 7 },
  { name: 'Devonport Royal Summer Sizzler', when: 'Jul', month: 7 },
  { name: 'Exeter Sprints', when: 'Sep', month: 9 },
  { name: 'Exeter Level 2 Meet', when: 'Oct', month: 10 },
  { name: 'Torquay Leander Club Championships', when: 'Oct–Nov', month: 10, club: true, href: 'competitions/club-championships/' },
  { name: 'Swim England South West Winter Regionals', when: 'Nov', month: 11 },
  { name: 'Dawlish Firecracker', when: 'Nov', month: 11 },
  { name: 'Plymouth Leander Christmas Meet (last chance meet)', when: 'Dec', month: 12 },
  { name: 'National Junior Arena League', when: 'Season', month: 0 },
  { name: 'National Arena League', when: 'Season', month: 0 },
];

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

// Months that have galas, in calendar order, plus the season-long leagues at the end.
export function programmeByMonth() {
  const groups = [];
  for (let m = 1; m <= 12; m++) {
    const galas = galaProgramme.filter((g) => g.month === m);
    if (galas.length) groups.push({ title: MONTHS[m - 1], short: MONTHS[m - 1].slice(0, 3), galas });
  }
  groups.push({ title: 'Through the season', short: 'Leagues', galas: galaProgramme.filter((g) => g.month === 0) });
  return groups;
}
