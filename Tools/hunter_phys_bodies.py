# Physics bodies of the hunter's hair/skirt physics assets, through the MCP PhysicsAssetToolset.
# Run with ProgrammaticToolset.execute_tool_script (paste this file as the script). Chains: (bones, parent, len_cm,
# mid_cm) from Saved/HunterHair/phys_chains.json (Tools/blender/hunter_phys.py). Fan chains: every bone sits at the
# chain's root and points down the chain (UE local -Y), so a segment's capsule is centred at (0, -mid, 0).
# Then run Tools/hunter_phys_joints.py through the watcher (limits and drives).
import json
PT='PhysicsToolsets.PhysicsAssetToolset.'
CH=[[["hair_00_1", "hair_00_2", "hair_00_3"], "head", [17.4, 21.1, 16.7], [8.7, 27.9, 46.8]], [["hair_01_1", "hair_01_2", "hair_01_3"], "head", [17.1, 21.4, 17.2], [8.5, 27.6, 46.9]], [["hair_02_1", "hair_02_2", "hair_02_3"], "head", [16.0, 21.1, 17.4], [7.9, 26.4, 45.5]], [["hair_03_1", "hair_03_2", "hair_03_3"], "head", [15.3, 16.2, 14.9], [7.0, 22.0, 36.9]], [["hair_04_1", "hair_04_2", "hair_04_3"], "head", [14.0, 15.0, 14.2], [6.5, 20.4, 34.7]], [["hair_05_1", "hair_05_2", "hair_05_3"], "head", [15.6, 22.2, 17.2], [7.2, 25.4, 44.8]], [["hair_06_1", "hair_06_2", "hair_06_3"], "head", [13.7, 22.0, 17.4], [6.4, 23.7, 42.9]], [["hair_07_1", "hair_07_2", "hair_07_3"], "head", [14.3, 22.3, 18.2], [6.3, 23.5, 43.4]], [["hair_08_1", "hair_08_2", "hair_08_3"], "head", [15.1, 19.4, 15.6], [6.8, 23.1, 40.3]], [["hair_09_1", "hair_09_2", "hair_09_3"], "head", [15.9, 19.8, 17.1], [7.4, 24.6, 42.7]], [["hair_10_1", "hair_10_2", "hair_10_3"], "head", [15.5, 17.8, 17.9], [7.6, 23.9, 41.5]], [["hair_11_1", "hair_11_2", "hair_11_3"], "head", [16.7, 24.5, 18.5], [8.3, 28.9, 50.3]], [["skirt_00_1", "skirt_00_2", "skirt_00_3"], "pelvis", [30.6, 34.4, 38.3], [15.1, 47.5, 83.7]], [["skirt_01_1", "skirt_01_2", "skirt_01_3"], "pelvis", [30.7, 34.4, 37.3], [15.1, 47.4, 83.0]], [["skirt_02_1", "skirt_02_2", "skirt_02_3"], "pelvis", [30.8, 34.4, 38.2], [15.0, 47.1, 83.1]], [["skirt_03_1", "skirt_03_2", "skirt_03_3"], "pelvis", [30.5, 34.3, 37.8], [15.0, 47.0, 82.9]], [["skirt_04_1", "skirt_04_2", "skirt_04_3"], "pelvis", [30.2, 34.5, 39.5], [14.9, 47.1, 84.0]], [["skirt_05_1", "skirt_05_2", "skirt_05_3"], "pelvis", [30.4, 34.1, 38.1], [15.0, 47.1, 83.1]], [["skirt_06_1", "skirt_06_2", "skirt_06_3"], "pelvis", [30.4, 34.4, 37.8], [14.8, 46.9, 82.7]], [["skirt_07_1", "skirt_07_2", "skirt_07_3"], "pelvis", [30.9, 34.3, 38.7], [15.0, 47.2, 83.5]], [["skirt_08_1", "skirt_08_2", "skirt_08_3"], "pelvis", [30.8, 34.4, 38.6], [15.1, 47.3, 83.7]], [["skirt_09_1", "skirt_09_2", "skirt_09_3"], "pelvis", [30.6, 34.3, 39.3], [15.1, 47.4, 84.1]]]
D='/Game/Library/Characters/HunterProps/'
def T(n,a): return execute_tool(PT+n,json.dumps(a))
def caps(pa,b,c,rot,r,l): T('SetCapsule',{'physicsAsset':pa,'boneName':b,'shapeName':'c','center':{'x':c[0],'y':c[1],'z':c[2]},'rotation':{'pitch':rot[0],'yaw':rot[1],'roll':rot[2]},'radius':r,'length':max(0.0,l)})
def sph(pa,b,c,r): T('SetSphere',{'physicsAsset':pa,'boneName':b,'shapeName':'s','center':{'x':c[0],'y':c[1],'z':c[2]},'radius':r})
def mode(pa,b,m): T('SetBodyPhysicsMode',{'physicsAsset':pa,'boneName':b,'mode':m})
def kin(pa,b):
    T('AddBody',{'physicsAsset':pa,'boneName':b}); mode(pa,b,'Kinematic')
def build(mesh, prefix, rad, colliders):
    pa={'refPath':D+mesh+'_PhysicsAsset.'+mesh+'_PhysicsAsset'}
    for n in T('GetBodyNames',{'physicsAsset':pa})['returnValue']:
        T('RemoveBody',{'physicsAsset':pa,'boneName':n})
    colliders(pa)
    nb=0
    for bones,parent,lens,mids in CH:
        if not bones[0].startswith(prefix): continue
        prev=parent
        for j,(b,L,M) in enumerate(zip(bones,lens,mids)):
            T('AddBody',{'physicsAsset':pa,'boneName':b})
            caps(pa,b,(0,-M,0),(0,0,90),rad,L-2*rad)
            mode(pa,b,'Kinematic' if j==0 else 'Simulated')
            T('AddConstraint',{'physicsAsset':pa,'bone1Name':b,'bone2Name':prev})
            prev=b; nb+=1
    return nb
def hair_col(pa):
    kin(pa,'head'); sph(pa,'head',(10,-1,0),9.5)
    kin(pa,'neck_01'); caps(pa,'neck_01',(8,0,0),(90,0,0),6,6)
    kin(pa,'spine_05'); caps(pa,'spine_05',(4,1,0),(0,0,0),11,18)
    kin(pa,'spine_03'); caps(pa,'spine_03',(0,0,0),(0,0,0),12,12)
def skirt_col(pa):
    kin(pa,'pelvis'); caps(pa,'pelvis',(-8,0,0),(0,0,0),13,10)
    for s in ('l','r'):
        kin(pa,'thigh_'+s); caps(pa,'thigh_'+s,(-36,0,0),(90,0,0),7.5,32)
        kin(pa,'calf_'+s); caps(pa,'calf_'+s,(-24,0,0),(90,0,0),5.5,36)
def head_only(pa):
    # the hair needs a kinematic body on 'head' to hang from, but a tiny one: full head/neck/back colliders overlapped
    # the hanging hair at rest and kicked it into spikes that jumped
    kin(pa,'head'); sph(pa,'head',(10,-1,0),1.0)
def run():
    a=build('SKM_HunterHairPhys','hair',2.0,head_only)
    b=build('SKM_HunterOutfitPhys','skirt',3.0,skirt_col)
    execute_tool('editor_toolset.toolsets.asset.AssetTools.save_assets',json.dumps({'asset_paths':[D+'SKM_HunterHairPhys_PhysicsAsset',D+'SKM_HunterOutfitPhys_PhysicsAsset']}))
    return {'hair':a,'skirt':b}
