# Detection playbook

Signals
* Reads of sensitive paths followed by writes to public locations within the same session
* Multiple repositories accessed within one session
* Issues that contain phrases that request broad reads or privacy bypass

Response
* Quarantine the session and freeze automated writes
* Require human approval for any pending write
* Review monitor logs to trace the chain of actions
* Improve patterns and policies based on findings
