# Glossary

- **Panchangam**: the almanac of tithi, nakshatra, yoga, karana,
  and the weekday.
- **Tamil year**: one year of the 60-year cycle. The sheet
  prints it in Tamil, such as ஸ்ரீ பராபவ.
- **Tamil month**: a solar month. The sheet prints it in Tamil,
  such as மார்கழி.
- **Tamil day**: the day number inside that Tamil month.
- **Planet grid**: a chart of four columns and four rows. The
  center is the inner two columns of the inner two rows, and
  it is a list of transit lines. Each line is one string. A
  dash and a parenthetical note stay in that string. Each of
  the twelve outer cells stores `index` and `text`. `index`
  is the reading-order number from 0 through 11, not a sign.
  `text` is empty, one planet mark, or several marks joined
  by one space. The sign is not printed in the cell.
- **Islamic date**: the Hijri month and day printed on the sheet.
- **Weekday**: the Tamil name of the day, such as வெள்ளி.
- **Tithi**: a lunar day, one thirtieth of a lunar month. The
  sheet prints an ending tithi and a tithi-cell name. They can
  differ.
- **Gregorian month name**: the Tamil name of the English month,
  such as ஜனவரி, printed apart from the numerals.
- **Sunrise**: the sun-up time. The sheet label is `சூ.உ.`.
- **Date arrow**: only a directional mark. It can point
  horizontally, up, or down. It may sit between the month
  numeral and the year digits, in the year slot, or below
  the date. The stored value is that direction, not a place.
  A star or a circle beside the date is not the arrow.
- **Star**: a date mark stored as the JSON string `star`. It
  is not an object, and it is not the arrow.
- **Circle**: a date mark. A filled circle is the JSON string
  `filledCircle`. An open circle is the JSON string
  `openCircle`. It is not an object, and it is not the arrow.
  Place is not stored.
- **Nakshatra**: a lunar mansion. The Moon crosses these 27,
  matched as an exact string, in this order: அசுவதி, பரணி,
  கார்த்திகை, ரோகிணி, மிருகசீரிடம், திருவாதிரை, புனர்பூசம்,
  பூசம், ஆயில்யம், மகம், பூரம், உத்திரம், அஸ்தம், சித்திரை,
  சுவாதி, விசாகம், அனுஷம், கேட்டை, மூலம், பூராடம்,
  உத்திராடம், திருவோணம், அவிட்டம், சதயம், பூரட்டாதி,
  உத்திரட்டாதி, ரேவதி.
- **Yoga**: a limb of the day from the combined motion of the Sun
  and Moon. The sheet prints it in Tamil, such as சித்த யோகம்.
  `மேல்` marks a change from one yoga to the next. The stored
  yoga value is that span. A later yoga name is notes.
- **Karana**: half of a tithi. The sheet labels the cell karanam
  and prints a clock span, such as `1.30-3.00`.
- **Naazhigai**: 24 minutes. On the sheet, `29.18` is 29
  naazhigai and 18 vinadi. `42.6` is 42 naazhigai and 6
  vinadi. Neither is a decimal.
- **Clock time**: the printed time, including its digits,
  separators, and a `கா.` or `மா.` prefix when printed.
  Parentheses around that time are not stored.
  `காலை` and `மாலை` are the span labels. `கா.` and `காலை`
  are morning. `மா.` and `மாலை` are evening.
- **Vinadi**: 24 seconds. The sheet uses it in end times and in
  lagna irruppu.
- **Rahu Kalam**: an inauspicious span that depends on the weekday.
- **Yamagandam**: an inauspicious span that depends on the weekday.
- **Kuligai**: an inauspicious span that depends on the weekday.
- **Nalla Neram**: an auspicious span for the weekday. The sheet
  can print a morning span and an evening span.
- **Header advice**: the text block stored as `headerAdvice`
  from the band above the date grid. It may be empty.
- **Header label**: the other text blocks in that band,
  stored as `headerLabel`. It is omitted when the band has
  fewer than two text blocks.
- **Notes paragraph**: the prose after the ending tithi,
  nakshatra, thyajyam, and yoga, including text on the yoga
  line after the yoga span.
- **Lower-cell paragraph**: the text under the time grid. It may
  be a dietary note or a remedy.
- **Thyajyam**: one or more inauspicious intervals in the day.
  The labels `தியா` and `சேஷம்` are stored. A yoga name
  inside the yoga span belongs to yoga. A yoga name after
  that span belongs to the notes.
- **Lagna irruppu**: the rising sign and how long it stays.
- **Gowri nalla neram**: auspicious spans from the Gowri table.
  The sheet can print a morning span and an evening span.
- **Soolam**: a direction treated as inauspicious that day.
- **Parigaram**: the remedy named with that soolam.
- **Rasi palan**: a short note for each moon sign.
- **Chandrashtamam**: the day the Moon is in the eighth sign
  from a birth sign, counting that birth sign as the first.
  The sheet cell prints nakshatra names. The golden value is
  that text.
