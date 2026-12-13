Load `security-reporting`. Work only on the verified finding in this task. Use its evidence, the owner's constraints and any vendor remediation guidance.

Write the smallest practical recommendation. For dependencies name the current and recommended version when supported, keeping every advisory ID. For a code change, include a suggested diff in the private task only if the supplied context is sufficient. Otherwise explain the missing information. Include ordinary regression checks and distinguish expected outcomes from results already observed.

If evidence conflicts, return to verify once with one question. Otherwise record “Suggested fix” and the validation status, notify the approved destination as configured, and `task_finish` with a short summary. Finishing your work does not close the security finding. Never change the repository, open a PR or start the Software Factory yourself.
