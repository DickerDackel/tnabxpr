tnabxpr - The GDD
==================

Synopsis
--------

This is totally not stolen from Ball X Pit to demonstrate that a hobbyist
level game like that can be made with python and pygame-ce.

A player is dropped in a tetris like narrow arena.  The player has a contingent
of balls that they can throw towards mobs that drop into the pit at the top.

Balls damage mobs depending on a combination of ball damage, mob health and armor.

Mobs fall in waves and formations into the level and slowly move towards the
bottom.  If they reach the bottom, the player loses.

Once all mobs are destroyed, the game progresses to the next wave, with
increasing difficulty.

The game is written in python using `pygame-ce`_.  The physics are managed by
`Nova Physics`_ It features `tinyecs`_ as the basic driver for the game,
particle effects from `patternengine`_, and game art from `kenney.nl`_.

.. _pygame-ce: https://pyga.me
.. _Nova Physics: https://github.com/kadir014/nova-physics
.. _tinyecs: https://github.com/dickerdackel/tinyecs
.. _patternengine: https://github.com/dickerdackel/patternengine
.. _kenney.nl: https://kenney.nl

Gimmick
-------

A crossover between top down scrolling shooter and arkanoid/breakout.

Mechanics
---------

Player
^^^^^^

* The player is free to move all over the map.
* They are blocked by walls, mobs and other enemies.
* Touching mobs, enemies, and projectiles by them will hurt the player by
  removing health.
* Once health has run out, the level is lost.

Player Upgrades
^^^^^^^^^^^^^^^

* Cumulative

  * Speed ups
  * Ball power up

* Addons

  * Defensive canons
  * Traps

    * Explosives
    * Burn
    * Poison cloud
    * Magnets
    * Catapults
    * ...

Mobs
^^^^

* Mobs are dropped into the arena from the top.
* They move down towards the bottom of the screen.
* Once they reach the bottom, the current round of the game is lost.
* Mobs can come with various strengths and boons which increase with progress
  of the game

  * Health will be reduced by ball hits
  * Armor will reduce damage from ball hits and also take damage itself
  * Mobs can fire projectiles in various patterns, aimed, directional, and random.  Bullet hell patterns might be an option (FIXME).

Hero Mobs
^^^^^^^^^

* Hero mobs are usually bigger
* Hero mobs can have different movement patterns

  * Dodge
  * Run down towards the bottom
  * Run into the player with different effects.

    * Impact damage
    * Detonate on impact
    * Shoot aimed at player

  * Heal normal mobs
  * ...

War Machines
^^^^^^^^^^^^

* War machines will drop between mobs, being protected by them, and able to
  shoot over their heads.
* Damage from war machine projectiles is much higher.
* Some projectiles from war machines impact an area rather than a direct hit.
* War machines have more health and armor than mobs.

Side Turrets
^^^^^^^^^^^^

* Side turrets sit on the wall of the arena and cannot be reached by balls.
* They fire in different patterns and with varying damage (see all examples
  above).  Again, bullet hell style patterns are on the table.

Loot Drops
^^^^^^^^^^

Mobs and war machines will randomly(?) drop loot in the form of floating cards
or other precious items.

* Treasure will increase score
* Cards will contain boons for the player and for balls

  * These boons can be combined up to a maximum amount (3?) to enhance player
    capabilities and ball features.
  * Unused boons stay in the player's chest, boons can be swapped at the
    beginning of each level.

* Potions will have temporarily enhancing effects like player speed, ball
  speed, ball damage.
* Health will heal the player.
* Poison will damage the player, either by reducing health (over time?) or
  limiting capabilities like movement speed or number of balls to throw.

Game Loop
---------

* The level begins with a countdown during wich the player is dropped at the
  bottom of the arena, but not yet able to move.
* Waves of enemies are dropped into the arena, slowly marching downwards.
* The player throws balls at all enemies, damaging them until their health is
  exhausted and they disappear.
* The player has do dodge enemy collisions and projectiles from enemies.
* If the player is hit my an enemy or projectile, the impact damage is reduced
  by the player's armor, the remaining damage is substracted from the player's
  health.
* If the player's healt drops to zero or below, the level is lost.
* If Mobs or war machines reach the bottom of the arena, the level is lost.
* If the player destroys all mobs and war machines, the level is won.
* After each level, statistics are shown, captured cards are displayed, bonus
  score is awarded for statistical goals like the time needed to solve the level.
* Before the next level starts, the playear can select a combination of boon
  cards they captured during a previous level to enhance or modify their
  skills for the upcoming level.
* Then the game loop repeats until all levels are exhausted.

  * Alternatively, come up with a method to rendomly generate levels with
    increasing difficulty, but solvable and keep progressing infinitely?

Credits
-------

* LucySir for discussions, game ideas, the Nova Physics engine

