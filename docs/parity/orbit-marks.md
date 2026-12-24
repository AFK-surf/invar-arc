# Orbit Logos, 24 December 2026

Compared the 14 integrations in the light and dark v2 preview at 2× with the
offscreen w7b preview. The reference is 1256 × 1748 pixels. The Pion preview
is one pixel narrower. Compare the common area without resampling.

The shared brand renderer uses the name when no custom mark or explicit icon
is given. The four connected integrations have a check at the top right.
The test checks the four Slack colours and the check geometry in both themes.
The 23 pt drawings replace the smaller single-colour silhouettes. GitHub and
Vercel follow the foreground. The other Orbit marks keep their brand colours.

The rings have different phases. Whole-frame mean absolute RGB error on the
0–255 scale increased from 8.724 to 8.924 in light and 17.150 to 17.446 in
dark. A larger mark at a different angle increases this error. The preview
background, shadows, filter selection and idle description also differ.
Review the individual marks beside the original. For motion, play the
unpaused preview at 60 fps, select GitHub at 900 ms and inspect frames 0–111.
