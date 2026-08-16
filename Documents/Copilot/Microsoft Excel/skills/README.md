# Custom skills
Skills help Copilot complete repeatable tasks for you. Once you enable a skill, Copilot will use it when relevant. Even when a skill is disabled, you can still tell Copilot to use it with an @mention in your request. For example, to call a skill titled "data-analysis", use @data-analysis in your request to Copilot.

A skill is a folder that contains editable files. Custom skills are created by you and saved in this OneDrive folder. If you find yourself asking Copilot for the same thing often, turn it into a skill to save yourself time. Feel free to edit your custom skills and enable or disable them anytime.

## Skill ideas to get you started
You could create a skill to:
- Bold the first column every time Copilot makes a table.
- Add a total row to the bottom of every table Copilot creates.
- Summarize data using the same headings and order each time.
- Use raw data to build a dashboard with summary tables, linked charts, and slicers that filter by month, region, or category.
- Reconcile two datasets (such as invoices against payments), highlight mismatches, and produce an exceptions list on a separate worksheet.
- Generate a project tracker from a task list. Add status columns, use red, amber, and green conditional formatting, and create a summary per task owner.

## Try out the example
Inside, you'll find a ready-to-use example folder named **make-calendar.example**. It tells Copilot how to make a monthly calendar in a worksheet. It's currently disabled.

To enable it:
1. Rename the folder to `make-calendar` by removing `.example`.
2. In Excel, open **Copilot > Manage skills > Custom skills**. Select **Refresh**.
3. Find the skill in the list and enable it.
4. Return to the Copilot chat and ask Copilot to insert a calendar. Check to see if the calendar has weekdays, correctly placed dates for the current month, and shaded weekends.

You can disable the skill in Custom skills.

## Create your own skill
The easiest way to start creating your own skill is to copy the example and then edit it.

1. Copy the `make-calendar` folder and rename it to describe your new skill. Use only lowercase letters, numbers, and hyphens, and don't start or end the name with a hyphen.
2. Open the folder and then open `SKILL.md`.
3. Change the `name` value to match your new folder name. A skill only works when the folder name and the `name` value match.
4. Change the `description` and instructions to fit your task: When Copilot should use the skill, and the steps it should follow.
5. Save the changes, and then select **Refresh** in Custom skills. Remember to enable the skill.

## What's included in a SKILL.md file
Every skill folder must contain one definition file named `SKILL.md`. The folder name changes for each skill, but this file must be named `SKILL.md`.

`SKILL.md` has two sections:
- The metadata section, at the top between the three dash delimiters (`---`), is called the frontmatter. It holds the **name** and a **description** that tells Copilot when to use the skill. This section is required.
- The body section is your instructions, telling Copilot how to do the task.

For more information about skills formatting, see [Agent skills: Specification](https://agentskills.io/specification).

## Enable and disable skills
- Open Copilot > Manage skills > Custom skills to see your skills and toggle each one on or off. Disabling a skill stops Copilot from using it automatically, but you can still use it with an @mention in your request.
- If you add or rename a skill in OneDrive, select **Refresh** in Custom skills so Copilot recognizes the change.
- To remove a skill from the list without deleting it, add `.example` to its folder name. Copilot skips any folder whose name doesn't match its `name` in SKILL.md.

## Test your skill
Ask Copilot to do the task your skill describes. If it follows your instructions, you're all set.

## If your skill doesn't appear
- Make sure your skill's folder name matches the `name` in its `SKILL.md` exactly. For example, a folder named `monthly-summary` needs `name: monthly-summary` in the SKILL.md metadata.
- Select **Refresh** in Custom skills.
- Give OneDrive a moment to update the folders, then refresh the list in Excel again.

## Tips and best practices
- Use one folder per skill, each with its own `SKILL.md` file.
- Give each skill a clear, descriptive name, and match the folder name to it exactly.
- In each `SKILL.md`, include a description telling Copilot when to use the skill, and instructions on how to do the task.
- Be specific. Clear instructions help Copilot follow your skills accurately.

## Learn more
[Copilot in Excel skills](https://go.microsoft.com/fwlink/?LinkId=2369926)
[Agent skills](https://agentskills.io)
