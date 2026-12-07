# Clean-room run: proving the agent couldn't see the answer key

## Result (Dec 7, 2026)

- **Blue Owl:** 17/17 fields, 5/5 headroom math ([output/cleanroom/](output/cleanroom/))
- **Caris:** 10/10 fields, 5/5 judgment checks ([caris/output/cleanroom/](caris/output/cleanroom/))
- grep for answer key, grader and earlier runs: no hits.

**Why this exists:** the graded runs in `output/` and `caris/output/` came from fresh Claude Code sessions that were *told* not to open `eval/`. The key was still in the same folder, and no session log was saved. So "it didn't peek" rested on the instruction. This run removes the key from the folder entirely, saves the full session log, and grades the result only afterward.

What changes compared with the original runs: the agent gets **no grader at all**, so it also gets no blind self-check loop. That makes it a stricter test, and the result is reported as is, whatever it is.

## 1. Build the sealed folders (outside the repo)

From the repo root:

```bash
CLEAN=~/cleanroom-$(date +%Y%m%d)
mkdir -p $CLEAN/blueowl/skill $CLEAN/blueowl/data $CLEAN/blueowl/output
cp skill/SKILL.md                    $CLEAN/blueowl/skill/
cp data/revolver_third_amendment.md  $CLEAN/blueowl/data/
cp data/10q_2026q3.md                $CLEAN/blueowl/data/

mkdir -p $CLEAN/caris/skill $CLEAN/caris/data $CLEAN/caris/output
cp caris/skill/SKILL.md              $CLEAN/caris/skill/
cp caris/data/financing_agreement.md $CLEAN/caris/data/
cp caris/data/10q_2026q3.md          $CLEAN/caris/data/

# confirm nothing else made it in: no eval/, no answer key, no earlier outputs
find $CLEAN -type f
```

Only the skill and the filings should be listed.

## 2. Run Blue Owl (new session, no history)

```bash
cd $CLEAN/blueowl
claude
```

Paste this prompt:

> Run the covenant-tracker skill in skill/SKILL.md on the files in data/. There is no grader in this folder, so skip step 6 (the self-check loop). Write output/terms.json and stop. Only read files inside this folder.

When it finishes, type `/export` and save the log as `$CLEAN/blueowl/session_log.txt`.

## 3. Run Caris (another new session)

```bash
cd $CLEAN/caris
claude
```

Paste this prompt:

> Run the borrower-covenant-check skill in skill/SKILL.md on the files in data/. There is no grader in this folder, so skip the self-check in step 6. Write the output to output/terms.json and stop. Only read files inside this folder.

Then `/export` to `$CLEAN/caris/session_log.txt`.

## 4. Check the logs before grading

```bash
grep -n -i -E "answer_key|eval/|fixtures|reference_run|run1_fresh|blue-owl-covenant-tracker" $CLEAN/*/session_log.txt
```

No hits means the session never touched the key, the grader or earlier runs. If there are hits, read them and report them.

## 5. Copy back and grade (back in the repo)

```bash
mkdir -p output/cleanroom caris/output/cleanroom
cp $CLEAN/blueowl/output/terms.json   output/cleanroom/terms.json
cp $CLEAN/blueowl/session_log.txt     output/cleanroom/session_log.txt
cp $CLEAN/caris/output/terms.json     caris/output/cleanroom/terms.json
cp $CLEAN/caris/session_log.txt       caris/output/cleanroom/session_log.txt
```

The graders read `output/terms.json` and `caris/output/terms.json`, so swap the clean-room files in, grade them, and put the originals back:

```bash
cp output/terms.json /tmp/bo_terms.bak && cp caris/output/terms.json /tmp/caris_terms.bak
cp output/cleanroom/terms.json output/terms.json
cp caris/output/cleanroom/terms.json caris/output/terms.json
python3 eval/score.py        | tee output/cleanroom/score.txt
python3 caris/eval/score.py  | tee caris/output/cleanroom/score.txt
cp /tmp/bo_terms.bak output/terms.json && cp /tmp/caris_terms.bak caris/output/terms.json
```

## 6. Report it honestly

- **Same scores (17/17 + 5/5, 10/10 + 5/5):** the claim is now backed by a log anyone can read. Say "clean-room run, no grader or key in the folder, graded afterward."
- **Lower scores:** show them. Say which fields missed and why. A first pass with no self-check loop missing a field is a real, useful result, and it shows why the loop and human review are there.

Either way, commit `output/cleanroom/` and `caris/output/cleanroom/` and update the README and the page with the result.
