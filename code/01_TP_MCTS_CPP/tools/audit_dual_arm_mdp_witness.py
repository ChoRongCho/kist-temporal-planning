"""Source-YAML positive-probability witnesses for Barman/Cafe MDP p1.

Usage: python3 audit_dual_arm_mdp_witness.py OUTPUT_DIRECTORY
These manually constructed paths certify feasibility, never guide the planner.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_yaml_witness import Witness

e=Witness('03_barman');op=e.perform
for name in (
    'fetch-new-bottle right gin gin-open gin-spare',
    'grasp left shot2',
    'fill-shot shot2 gin left right gin-spare',
    'pour-shot-to-clean-shaker shot2 gin shaker1 left l0 l1',
    'clean-shot shot2 gin left right',
    'fill-shot shot2 tonic left right tonic-open',
    'pour-shot-to-used-shaker shot2 tonic shaker1 left l1 l2',
    'leave left shot2',
    'grasp left shaker1',
    'shake drink1 gin tonic shaker1 left right',
    'pour-shaker-to-shot drink1 shot1 left shaker1 l2 l1',
):
    op(name)
e.save('barman',sys.argv[1])
e=Witness('04_cafe');op=e.perform
for name in ('fetch-napkins left supply1 pack1','prepare-napkin right cup1 supply1','pick-spoon right spoon1','stir-fast right spoon1 cup1','stir-slow right spoon1 cup1','stir-slow-task right spoon1 cup1'):
 op(name)
i=next(i for i,a in enumerate(e.model.data['grounded']) if a['name']=='hold-cup left cup1');start=e.replay.now;e.start(i)
op('stir-fast-held right spoon1 cup1');e.advance(start+8);op('return-spoon right spoon1');e.save('cafe',sys.argv[1])
