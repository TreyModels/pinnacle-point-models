# START HERE: run rev6

Your job is to **run one script and hand back one zip file.** Everything is already written, fixed and tested. You are not designing, debugging, porting or optimizing anything.

## Rules

1. **Do not edit, create or delete any file** in `src/`, `rev5/`, `rev6/` or the project root. The only files that change are the ones the script writes in `results/`.
2. **Do not do any speed, profiling, porting or engine work.** Everything runs in JavaScript with Node. Nothing needs to be built or installed except Node 18 or newer.
3. **Do not read the code to "understand" it before running.** Run the commands below in order.
4. If a step prints `STOP`, do exactly what that line says. If it says to rerun, rerun the same command. Finished runs are kept and skipped.
5. Don't interpret the results. Trey and Claude will do that.

## Step 1: go to the folder

Open Terminal and go to the unzipped `release-capture-abm` folder, for example:

```
cd ~/Downloads/release-capture-abm
```

## Step 2: dry run (about 10 to 20 minutes)

```
QUICK=1 bash run_rev6.sh
```

It must end with a line starting `=== DRY RUN COMPLETE`.

If it stops with `STOP` instead, follow that line. If it still fails, send Trey the last 40 lines of `results/run_rev6_quick.log` and stop.

## Step 3: the real run (about 2.5 to 4.5 hours on an M1 MacBook Air)

```
caffeinate -i bash run_rev6.sh
```

- Keep the charger in and the lid open. `caffeinate` stops the Mac from sleeping.
- Progress lines look like `12/96 done, 0 errors, elapsed 4.1 min, about 30.2 min left`. Each test runs in batches, so the "minutes left" figure resets between batches. That is normal.
- If the run is interrupted (Terminal closed, Mac slept), run the **same command** again. It resumes.
- It ends with `=== ALL DONE in N minutes. Hand back rev6_results.zip ===`.

## Step 4: hand back

Give Trey the file `rev6_results.zip` from the project folder. Tell him how many minutes the run took (printed at the end). Nothing else is needed.

---

Background, only if you need it: `PREREG_rev6.md` holds the predictions and rules. `WHAT_CHANGED_rev5.md` describes the model, with a rev6 section at the end. `luna_rev5_results/` holds the previous round. `reference/` holds old briefs.
