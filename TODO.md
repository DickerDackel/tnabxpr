# TODO (in no specific order)

- [ ] replace per-entity cronjobs with G.crond?  Why would entities have their
    own cronjob, wenn a central one would run exactly the same schedules?
- [ ] You Won bug
- [ ] remove card drop demo, does nothing yet.
- [ ] create boon and loot system
- [ ] implement actual loot drops and boons

# Done (newest first)
- [x] remove temporary random passthrough balls
- [x] mouse rel on minime is b0rken

    That was actually a design bug in ddframework.  The framework handed
    events to the states one by one.  Reading relative mouse position resets
    after the read, so doing that in the event handler more than once per
    frame, which can happen, drops the actual mouse movement.

    ddframework has been changed to put the event looping responsibility in
    the hands of the states, by handingn them a list now.
- [x] Make mouse relative
