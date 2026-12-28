from ps_survey import *
def run():
    w=loadscene('LFT')
    actor=next(o for o in ACTORS.get_all_level_actors()if isinstance(o,u.LevelSequenceActor))
    seq=actor.get_sequence()
    b=seq.get_bindings()
    out=[]
    for q in b:
        p=q.get_parent()
        name=str(p.get_name()) if p.is_valid() else ''
        out.append([str(q.get_name()),str(q.get_display_name()),str(q.get_possessed_object_class().get_name()),name])
    candidates=['LevelSequenceActor','MovieSceneSequencePlaybackParams','LevelSequence','MovieSceneBindingProxy','LevelSequenceEditorBlueprintLibrary','SequencerTools','MovieSceneSequenceExtensions','MovieSceneSequencePlayer']
    tools={s:[n for n in dir(getattr(u,s)) if not n.startswith('_')and any(m in n for m in ('bound','binding','object','playback','update_method','position_type','time','jump'))]for s in candidates if hasattr(u,s)}
    return dict(path=seq.get_path_name(),n=len(out),tracks=out,api=tools,actor=actor.get_name(),floor=[(a.get_actor_label(),a.get_name())for a in ACTORS.get_all_level_actors()if a.get_actor_label() in ('Leaf','District','N6','Sled','Cradle','Washer','Sensor','Plug','Entry_1')])
