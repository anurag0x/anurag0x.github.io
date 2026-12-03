// "Hey Uli" detection. Speech engines hear "Uli" in many ways ("ooh like", "you lee", "Julie"…),
// so besides a list of common spellings, one or two words after a greeting count when they
// sound like "u-li": an optional h/j/y/w(h), an "oo/u/o/ou" sound, an "l", then an ending
// like "ee/i/y/ike". Returns what was said after the name ("" for just "Hey Uli"), or null.

// the common spellings (the original list)
const WAKE = /\b(?:hey|hi|hello|ok|okay|hay)\s*,?\s*(?:uli|ulli|ooli|oolie|oolee|uly|ulee|ulie|uley|ully|oli|olly|ollie|oly|hooli|huli|holy|julie|juli|uri|ule|u\s?li|u\s?lee|you\s?li|you\s?lee|lee|li|ali|lily|lilly)\b[\s,.!?-]*(.*)$/i;
const GREETING = /^(?:hey|hi|hii|hai|hay|hello|helo|ok|okay|a|ay|he)$/;
// the name with spaces removed, e.g. "oohlike", "youlee", "wholee", "julie", "ooly"
const NAME = /^(?:h|j|y|wh|w)?(?:oo+h?|ou|u+|o+)l+(?:i|ii|ee|ie|y|ey|e|ike|ai|ay|a)?$/;

export function matchWake(heard: string): string | null {
  const m = heard.match(WAKE);
  if (m) return (m[1] || "").trim();
  const words = heard.toLowerCase().replace(/[^a-z\s']/g, " ").split(/\s+/).filter(Boolean);
  for (let i = 0; i < words.length; i++) {
    if (!GREETING.test(words[i])) continue;
    for (const n of [1, 2]) {
      const name = words.slice(i + 1, i + 1 + n).join("").replace(/'/g, "");
      if (name && NAME.test(name)) return words.slice(i + 1 + n).join(" ");
    }
  }
  return null;
}
