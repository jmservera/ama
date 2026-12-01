# Details
* bulk_edits.py: in the Entra branch of _fresh_actor, `actor = identity.verified(user)`; then treat `actor.get("view_only")` as None.
* forms.py _actor and resident_decisions.resident_recorder: same one-condition refusal.
* No change to non-Entra paths, sensor_consumer.py or meter fields.
