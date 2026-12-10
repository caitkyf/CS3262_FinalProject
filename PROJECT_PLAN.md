# CS/DS 3262 song recommendation project plan

**Due Tuesday, December 15, 2026, at 11:59 PM.** Form a team of 2–4 students. Submit the code and a PDF using the course report template. Put ten ranked recommendations for each of three sample students in the appendix.

**Working scope.** Use the class CSV and its genre, release era, and song language fields. The model settings, sample students, and daily milestones below are suggested team decisions. The report follows the instructor’s song recommendation rubric.

| Date | Milestone | Ready when |
|---|---|---|
| Wed, Dec 9 | Set up the project and audit the survey | Everyone can load the same CSV and reproduce the starting counts. |
| Thu, Dec 10 | Clean the catalog, encode the features, and make the plots | Every student’s submissions map to catalog songs. Four figures have captions. |
| Fri, Dec 11 | Implement the baseline and three similarity setups | Each method returns ten distinct, eligible songs for a sample student. |
| Sat, Dec 12 | Run the hide-one-song evaluation | All four methods have scores for the same eligible cases and a summary table. |
| Sun, Dec 13 | Inspect three profiles and remove one feature | The appendix has 30 ranked entries. The team can explain specific choices and changes. |
| Mon, Dec 14 | Write and review the report | All nine sections, figures, results, limitations, contributions, and appendix are in the draft PDF. |
| Tue, Dec 15 | Reproduce the results and submit | A teammate can run the code from the beginning and verify the figures and tables. The code and final PDF are submitted. |

## 1. Load the data and define the task

- [ ] Assign an owner to each task. With four people, one possible split is data, plots and report assembly, recommendation methods, and evaluation. With two people, combine data with plots and methods with evaluation. Each person writes up their own work.
- [ ] Start a notebook or scripts that load the supplied CSV. Begin the report with the question “Given a student’s submitted songs, which ten other songs in the class catalog are most similar?”
- [ ] Audit the ten input columns. Explain that each row is one submission. Distinguish the language of the **song** from the languages the **student** uses. Use the masked student ID to group songs into profiles.
- [ ] Reproduce the starting counts. There are **266 submissions**, **192 students**, **258 distinct title–artist pairs**, and **six tracks submitted by multiple students** when case and whitespace are normalized. There is one blank gender and one blank hometown. The five core song fields are populated.

## 2. Build the catalog and prepare the features

- [ ] Build a **song catalog** with one row per normalized title and artist. Keep the original spelling for display. Build a separate **student–song table** with one row per distinct student and song. A track shared by three students gets one catalog entry and three student–song entries.
- [ ] Review likely title–artist aliases. I suggest merging “Agora Hills” by “Doha cat” with the “Doja cat” entry because the same student submitted both with identical genre, era, and language. I also suggest merging “Paris” by “Chainsmokers” and “The Chainsmokers.” Apply these as two explicit corrections so the decisions can be reproduced.
- [ ] Review inconsistent labels. Record any mappings you make, such as treating “No lyrics” and “No language” as the same category. Split a value such as “English;Korean” into two language tags.
- [ ] Document how conflicts are resolved. A workable rule is to choose the most frequent normalized value for each song field and use the earliest recorded submission to break a tie. Use the resulting catalog genre consistently in the evaluation. For example, students labeled “Hard to Explain” by The Strokes as both Rock and Indie / Alternative. One student submitted “Sweet Disposition” twice with conflicting eras.
- [ ] Encode genre and era with one indicator per category and language with one indicator per tag. Under this plan eras match when they are in the same release band. Explain that choice and your treatment of missing values in the report.
- [ ] Check the resulting tables. With case and whitespace cleanup alone, expect 265 student–song pairs, 34 eligible students, and 107 hide-one-song cases. With both suggested aliases merged, expect **256 catalog songs**, **seven shared tracks**, and **264 student–song pairs**. Of 192 profiles, **159 contain one distinct song** and **33 contain two or more**. Recalculate these figures if you make other identity corrections.

## 3. Make four figures

Use the cleaned song catalog as the counting unit. Give each plot a title, labeled axes, and a caption explaining a finding.

1. Plot song counts by genre.
2. Plot song counts by release era, with the bands in chronological order.
3. Plot song counts by language. Count a multilingual song under each of its tags and explain this in the caption.
4. Plot genre against era. Size each point by the number of songs in that combination and include a size legend, or use jitter so overlapping songs are visible.

If the team adds numeric features such as audio measurements, also include a pairplot and explain feature scaling and how unmatched songs were handled.

## 4. Build four recommendation methods

Give all four methods the same profile and eligible songs. For the three similarity methods, compare each candidate with each visible profile song, then average those similarities. Exclude songs already in the visible profile, rank the remaining candidates, and return ten distinct tracks with titles and artists.

| Method | Suggested implementation |
|---|---|
| Random baseline | Shuffle the eligible songs with a fixed seed and take the first ten. |
| Setup A · Genre only | Give a song pair 1 point for a genre match and 0 otherwise. |
| Setup B · Equal weights | Average the genre match, era match, and language overlap scores. |
| Setup C · Double genre weight | Give genre two votes, era one, and language one. Divide the sum by four. |

For the language score, divide the number of shared language tags by the number of distinct tags in the two songs combined. English/Korean compared with English gives 1/2. Genre and era matches each score 0 or 1. For tied similarity scores, generate a reproducible shuffled catalog order and use it as the secondary sort key across setups. Record the seed and weights before evaluation.

**First manual check.** Student S009 submitted “Renegade” by Styx and “1982” by Randy Travis. Hide “1982” and verify that only “Renegade” builds the profile, “Renegade” is excluded from candidates, and “1982” stays eligible. Inspect one candidate’s score by hand.

## 5. Run the required evaluation

1. Select students with at least two distinct songs. Within each profile, take turns hiding each song exactly once.
2. Build the profile from the visible songs and run all four methods on the same eligible catalog. Keep the hidden song’s identity and genre out of the student profile. After generating the list, look up the hidden genre as the reference label for evaluation.
3. Calculate **precision at 10** as the number of recommended songs sharing the hidden song’s genre divided by ten. Four matching recommendations score 0.40, including when all four are different songs from the hidden title.
4. Save the student ID, hidden song, method, number of genre matches, and score for each case. Average across the same cases for every method.
5. With both proposed aliases merged, check that each method has **105 scores**, for **420 case–method results**. The general check is one case per distinct song belonging to an eligible student, run once for each method. Each list must have ten distinct songs and zero visible-profile songs.
6. Put the four mean scores and their differences from the baseline in one results table. Explain what the differences imply, including ties or a baseline that performs well. Keep the original results if a proposed method disappoints.

## 6. Explain three sample lists and remove one feature

- [ ] Use the complete profiles for three clearly labeled appendix examples. Suggested selections are **S094** (three English-language Rock songs in one era), **S032** (three Chinese-language songs across two genres), and **S059** (three different genres across multiple eras and languages). These give different tests of the same method.
- [ ] Use one documented setup for all three lists. For each list, show ranks 1–10, title, and artist. Explain why specific songs ranked highly and judge at least one strong or questionable match for each student.
- [ ] Run the same setup again with genre removed, keeping the profiles, eligible songs, and tie order fixed. Show a before-and-after comparison for at least one student. Identify which songs entered, left, or changed rank and explain why. If a list stays the same, explain which remaining features or ties account for it.

## 7. Assemble the report in the instructor’s order

Fill in the project name, student names, and project option on the cover. Use the template headings below.

| Section | Material to include |
|---|---|
| 1. Problem statement | Who receives the recommendations, the input songs, and how the top ten would be used. |
| 2. Data | Source, column descriptions, counts, shared songs, and missing values. |
| 3. Exploratory analysis | The four figures and what each reveals. |
| 4. Data preparation | Song identity, duplicate conflicts, category encoding, languages, and missing-value rules. |
| 5. Models and validation | Baseline, three setups, profile scoring, tie policy, and hide-one-song design. |
| 6. Test results | Four-method results table, explanation of precision at 10, and judgments about the three sample lists. |
| 7. Interpretation | Reasons for specific recommendations and the feature-removal comparison. |
| 8. Limitations | Use actual examples. Consider the one-song profiles excluded from evaluation, conflicting genre labels, identical feature vectors, and how little a genre match tells us about personal enjoyment. |
| 9. Team contributions | What each named team member implemented, checked, or wrote. |
| Appendix | Three complete, labeled top-ten lists. |

## 8. Reproduce and submit

- [ ] Have a teammate run the notebook or scripts from the beginning using the supplied CSV. Include a short run instruction and the expected input filename with the code.
- [ ] Verify that the generated counts, method scores, figures, and sample lists agree with the report. Open the exported PDF and check that axes, legends, and all 30 appendix entries are readable.
- [ ] Check coverage against the rubric. Problem and data understanding 15%, exploration 15%, feature preparation 20%, methods 20%, evaluation 15%, and interpretation, limitations, clarity and report quality 15%.
- [ ] Submit **the code and the final PDF** by **11:59 PM on Tuesday, December 15**.
