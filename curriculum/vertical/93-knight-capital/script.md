# Script

Status: draft two, 15 Dec 2026. The creator found draft one's hook too weak to hold a viewer for 6 seconds, so it now opens on the cost and the cause together, with Mochi's panic by 3 seconds (tightened from a suggestion the creator brought), for Thursday 17 Dec at 8:00 AM Kathmandu. Waiting on the creator before the take.

A short film based on real events: the SEC's 2013 order on Knight Capital (Release No. 34-70694), the source of every fact below. The creator asked for it to play like a movie and chose a tension score. They asked me to pick the storytelling style, so this is a narrated docu-drama. A calm, deep narrator tells the true story, and Pip and Mochi act it out in short scenes, each opened by a timestamp card. It starts cold in the middle of the disaster, goes back to 2003, then runs forward to the bell, the failed fix and the cost.

Pip and Mochi play fictional stand-ins at the firm. Nobody real is portrayed, and the first card says so: "Based on the SEC's findings. Characters are fictional." The technician who missed the server is never named in the order, and the film doesn't guess at why he missed it. The narrator says the report never says why.

The shape, checked against the last two episodes. VR91 and VR92 were both two-hander comedies where Pip makes a mistake and Mochi explains it. This one is a narrated film: a cold open, a flashback, a ticking clock, a fix that makes things worse, and the cost.

## Copy for ElevenLabs

```text
Narrator: This Wall Street giant is bleeding money, all because someone updated seven of its servers instead of eight.
Mochi: Pip, we're buying and selling millions of shares nobody asked for, and there's no button to stop it!
Pip: That can't be us, the new code went out last week without a single error.
Narrator: It's the first of August, 2012, at Knight Capital, which handles about one in ten stock trades in America. By the time this stops, it will have lost four hundred and sixty million dollars, and the cause has been sitting on its servers for nine years.
Narrator: In 2003, Knight stopped using an old feature called Power Peg, but nobody deleted the code. It stayed on the servers, switched off, waiting for a flag to say yes. Two years later, someone moved the check that told it to stop once an order was filled, and nobody tested it again, because nobody planned to run it.
Narrator: In July 2012, the team wrote new code for a new trading program, and to switch it on, they reused Power Peg's old flag.
Pip: That's the new code copied to every server, so we're ready for launch day.
Narrator: There were eight servers. The new code reached seven of them, nobody checked the eighth, and the report never says why.
Narrator: At 8:01 on launch morning, Knight's systems started emailing a warning that said Power Peg disabled. Ninety-seven of them arrived before the market opened, and nobody acted on a single one.
Narrator: At nine thirty, the orders came in with the flag set to yes. Seven servers ran the new code. The eighth woke up Power Peg, and with its stop check gone, it kept firing orders into the market for every order it received.
Mochi: We've traded millions of shares in a few minutes, so where's the switch that turns this off?
Pip: There isn't one, so let's roll back the new code and put everything back the way it was.
Narrator: They took the new code off the seven healthy servers. But the flag still said yes, and the old code was still underneath, so now all eight servers were running Power Peg.
Mochi: Pip, it's getting faster, what did you just do?
Narrator: When it finally stopped, two hundred and twelve customer orders had turned into four million trades, three hundred and ninety-seven million shares, and a loss of four hundred and sixty million dollars.
Pip: All of that, because of one server we forgot.
Mochi: And code nobody deleted, and an old flag we gave a new job.
```

About 330 words, so about 2 minutes 10 seconds with the pauses. The narrator is Brian, a deep American documentary voice. Pip and Mochi keep Liam and Callum.

## On screen

The scene cards, each the date and time in mono type at the top of the frame:

1. Frame 0, the hook: a loss counter already falling, in red at the largest size on screen, with the headline `-$10,000,000 / MIN` over it and Pip's face lit by flashing red screens. The screen carries the number, so the narrator's first sentence adds the cause: someone updated seven servers instead of eight. Mochi's panic lands by the 3-second mark. By the 6-second mark the viewer has the money, the mistake and the question of how one server does that.
   Then the card `1 AUGUST 2012 · 9:31 AM`: the trading floor, with screens pouring orders.
2. `2003`: the server room. A box labelled POWER PEG is switched off and slid into rack 8, still plugged in.
3. `2005`: the code card shows the stop check moving out of Power Peg. Nobody re-tests it.
4. `27 JULY 2012`: at night, Pip copies the new code rack by rack, and racks 1 to 7 turn green. Rack 8 keeps its old light. The code card shows the reused flag: `if (flag == "Y") runRLP()` on seven servers, `if (flag == "Y") powerPeg()` on the eighth.
5. `1 AUGUST 2012 · 8:01 AM`: an inbox counter climbs to 97 "Power Peg disabled" emails, unopened.
6. `9:30 AM`: the bell. The flag flips on all eight. Seven run the new code and rack 8 starts firing. An executions counter and a clock run.
7. The rollback: racks 1 to 7 flip back to the old code, and the whole row turns red.
8. The cost: 212 orders, 4,000,000 trades, 397,000,000 shares, $460,000,000, at the largest size on screen.
9. The end card: delete dead code, never reuse a flag, let a script check every server.

## Facts that must stay exact (SEC order, paragraph numbers)

- The headline's "$10,000,000 / MIN": $460 million over about 45 minutes is $10.2 million a minute (¶17, the arithmetic is in the run). A falling counter in the hook runs at that rate.
- "Buying and selling millions of shares nobody asked for, and there's no button to stop it": more than 397 million shares in about 45 minutes, long and short positions both (¶17), and no procedure to halt SMARS (¶21).
- "Someone updated seven of its servers instead of eight": one of Knight's technicians didn't copy the new code to one of the eight servers (¶15).
- Knight's trading was about ten percent of all trading in listed US stocks in 2011 and 2012 (¶11).
- The new RLP code reused a flag that formerly switched on Power Peg. Power Peg was still on the servers and could still be called (¶13).
- Knight stopped using Power Peg in 2003. In 2005 the cumulative-quantity check that stopped it once an order was filled was moved, and Power Peg was not re-tested (¶14).
- From 27 July 2012 the code went out in stages. A technician didn't copy it to one of the eight SMARS servers, and nobody reviewed the deploy (¶15).
- On 1 August the seven updated servers worked. The eighth ran Power Peg and kept sending child orders for each parent order (¶16).
- 212 parent orders became 4 million executions in 154 stocks, more than 397 million shares, in about 45 minutes, and a $460 million loss (¶17).
- From 8:01 AM ET, automated emails mentioning "Power Peg disabled" were sent, 97 of them before the 9:30 open. Nobody acted on them (¶19).
- Knight had no procedure to halt SMARS (¶21).
- Knight uninstalled the new code from the seven correct servers, and that made it worse: incoming orders activated Power Peg on those servers too (¶27).
- The SEC fined Knight $12 million (¶ on penalties). The script doesn't use this.
