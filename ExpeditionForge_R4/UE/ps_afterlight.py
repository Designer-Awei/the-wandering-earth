"""Create the 07 reel, its linked texture and a sample-accurate PCM mix. UE editor only."""
from core import *
BANK=BASE+'/Cinematics'
STEM='PS_Afterlight'
def run():
    movie=E/'Content/Movies'/(STEM+'.mp4')
    wav=B/'Afterlight/Delivery/Glide'/('S_'+STEM+'.wav')
    assert movie.is_file()and wav.is_file()
    locator='./Movies/'+movie.name
    source=new(BANK+'/FMS_'+STEM,u.FileMediaSource,u.FileMediaSourceFactoryNew())
    props(source,file_path=locator,precache_file=False)
    assert str(get(source,'file_path'))==locator
    save(source)
    player=new(BANK+'/MP_'+STEM,u.MediaPlayer,u.MediaPlayerFactoryNew())
    props(player,play_on_open=True,loop=False)
    save(player)
    picture=new(BANK+'/MT_'+STEM,u.MediaTexture,u.MediaTextureFactoryNew())
    props(picture,srgb=True,auto_clear=True,new_style_output=True,enable_gen_mips=False,
          clear_color=u.LinearColor(0.,0.,0.,1.),address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP)
    # SetMediaPlayer only writes CurrentPlayer, which PostLoad replaces.
    props(picture,media_player=player)
    assert get(picture,'media_player')==player
    assert picture.get_media_player()==player
    save(picture)
    audio=BANK+'/'+wav.stem
    if ARG=='sound' or not AS.does_asset_exist(audio):
        task=props(u.AssetImportTask(),filename=str(wav),automated=True,destination_path=BANK,destination_name=wav.stem,
           save=False,replace_existing=True,replace_existing_settings=True)
        TOOLS.import_asset_tasks([task])
        sound=next(x for x in task.get_objects()if isinstance(x,u.SoundWave))
        props(sound,looping=False,priority=4.9)
        sound.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
        props(sound,loading_behavior=u.SoundWaveLoadingBehavior.FORCE_INLINE)
        save(sound)
    sound=load(audio,u.SoundWave)
    assert get(sound,'num_channels')==2 and abs(get(sound,'duration')-54.)<.0001 and not get(sound,'looping')
    return dict(path=locator,bindings=[a.get_path_name() for a in [source,player,picture,sound]],
        inline=str(get(sound,'loading_behavior')),duration=get(sound,'duration'),sha256=hashlib.sha256(wav.read_bytes()).hexdigest())
