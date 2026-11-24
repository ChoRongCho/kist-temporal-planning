"""Source-YAML positive-probability witnesses for Barman/Cafe MDP p1.

Usage: python3 audit_dual_arm_mdp_witness.py OUTPUT_DIRECTORY
These manually constructed paths certify feasibility, never guide the planner.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_yaml_witness import Witness

e=Witness('03_barman');op=e.perform
for name in ('fetch-new-bottle right gin gin-open gin-spare','grasp left shot1','fill-shot left right shot1 gin gin-spare','pour-first left shot1 shaker1 gin drink1','clean-shot left right shot1','fill-shot left right shot1 tonic tonic-open','pour-second left shot1 shaker1 tonic drink1','clean-shot left right shot1','leave left shot1','grasp left shaker1','shake left right shaker1 drink1','serve left right shaker1 shot1 drink1','leave left shaker1'):
 op(name)
e.save('barman',sys.argv[1])
e=Witness('04_cafe');op=e.perform
for name in ('fetch-napkins left supply1 pack1','prepare-napkin right cup1 supply1','pick-spoon right spoon1','stir-fast right spoon1 cup1','stir-slow right spoon1 cup1','stir-slow-task right spoon1 cup1'):
 op(name)
i=next(i for i,a in enumerate(e.model.data['grounded']) if a['name']=='hold-cup left cup1');start=e.replay.now;e.start(i)
op('stir-fast-held right spoon1 cup1');e.advance(start+8);op('return-spoon right spoon1');e.save('cafe',sys.argv[1])
