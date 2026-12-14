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
    'open-lid left shaker1',
    'grasp left jigger1',
    'fill-jigger jigger1 gin left gin-dispenser',
    'pour-first-ingredient left jigger1 shaker1 gin',
    'place-on-rinser left jigger1 rinser1',
    'press-rinser left rinser1 jigger1',
    'take-from-rinser left jigger1 rinser1',
    'fill-jigger jigger1 tonic left tonic-dispenser',
    'pour-second-ingredient left jigger1 shaker1 gin tonic gin-tonic',
    'leave left jigger1',
    'close-lid left shaker1',
    'grasp right shaker1',
    'shake right left shaker1 gin-tonic',
    'leave right shaker1',
    'open-lid left shaker1',
    'grasp right shaker1',
    'pour-into-glass right shaker1 glass1 gin-tonic',
    'grasp left glass1',
    'serve left glass1 gin-tonic plate1',
):
    op(name)
e.save('barman',sys.argv[1])
e=Witness('04_cafe');op=e.perform
for name in ('pick left napkin1 tissuebox1', 'place left napkin1 counter1',
             'pick right napkin1 counter1', 'place right napkin1 tray1',
             'pick right cookie1 cookieplate1', 'place right cookie1 tray1',
             'pick-spoon right spoon1'):
    op(name)
i=next(i for i,a in enumerate(e.model.data['grounded']) if a['name']=='hold-cup left cup1')
e.start(i)
op('stir-fast-held right spoon1 cup1')
op('stir-slow-task right spoon1 cup1')
op('return-spoon right spoon1')
op('pick-cup right cup1')
op('place right cup1 tray1')
e.save('cafe',sys.argv[1])
