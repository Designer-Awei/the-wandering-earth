"""Independent graphics experiments. Loaded solely in the Sim project.
A: skip terms with an identically zero weight or already saturated return.
Do not alter the fixed world-space sample lattice, noise scales, shadow
distances, lighting, layer boundaries or weights. V_LFT_Convection is BGRA8
linear with interpolated mip levels, so its components stay in [0,1].
"""
def revision(name,code,batch):
    assert batch in ['A','B','C']
    def edit(old,new):
        nonlocal code
        assert code.count(old)==1,old
        code=code.replace(old,new)
    if name=='BoilerPlume':
        # Offset snow mist is identically transparent past this slab or
        # after distance fading. Retain the original 43 half-step sites.
        edit('float h=saturate(p.z/62.);','[branch] if(p.z<-.48 || p.z>57.86)return 0.;\n        float h=saturate(p.z/62.);')
        edit('if(farT<=nearT)return 0.;','[branch] if(farT<=nearT || nearT>=1280.)return 0.;')
        edit('if(radial>1.71)return 0.;','[branch] if(radial>1.71)return 0.;')
        edit('if(dens>.005){','[branch] if(dens>.005){')
        return code
    assert name=='Stratum'
    # Stream.r,a enter solely through lift*valley, which is exactly zero for
    # index<=118. Test with a small buffer. Stream is expensive trilinear 3D.
    s0=code.index('        float2 w=float2(.824*p.x-')
    s1=code.index('        float4 hull=',s0)
    stream=code[s0:s1]
    code=code[:s0]+code[s1:]
    edit('        float lift=.63*', '''        float4 stream=0.;
        [branch] if(index>117.99) {
'''+stream.replace('float4 stream','stream').rstrip()+'''
        }
        float lift=.63*''')
    # For z <-21.5, even after max positive hull offset (+13.5), shelf,
    # bridge (bounded index <164), valley and backfill are all zero.
    edit('if(p.z< -25.5 || p.z>545.)','[branch] if(p.z< -21.51 || p.z>545.)')
    # The maximum magnitude of the two erosion dots together is .5915.
    # For core >= 1 the remaining rim factor <.056, so the minimum
    # possible core is >.966. In this region the final ramp has saturated.
    edit('if(footprint<16. && rim>.001)', '[branch] if(footprint<16. && rim>.001 && core<1.)')
    # A footprint >=5.2 already omits the filament.
    for decision in ['if(footprint<5.2)','if (fill<.007)','if (depth<.00014)','if (opacity<.00024)','if (valleyWeight>0.)','if(section>.01)','if(sceneMetres<=5.)','if(ice>.002)','if(band<.005)','if(veil<.002)']:
        if decision in code:edit(decision,'[branch] '+decision)
    if 'if(depth<.00014)'in code:edit('if(depth<.00014)','[branch] if(depth<.00014)')
    # Identical support for clear, including its final sky-column fill.
    edit('if(through>.001 && horizon<-.008 && H>.34 && sceneMetres>1260.)', '[branch] if(through>.001 && horizon<-.009 && H>.342 && sceneMetres>1380.)')
    if batch=='A':return code
    # The synoptic interior smoothstep is already 1 at coverage >= .36
    # and zero at <= -.36. Erosion taps carry a zero fringe there.
    old='''        float4 lobes=vol.SampleLevel(vs,(p+shift)*float3(.105,.114,.291),max(.0,log2(width*29.2)));'''
    edit(old,'')
    edit('        coverage+=fringe*dot(lobes', '''        float4 lobes=0.;
        [branch] if(abs(coverage)<.36){
            lobes=vol.SampleLevel(vs,(p+shift)*float3(.105,.114,.291),max(.0,log2(width*29.2)));
        }
        coverage+=fringe*dot(lobes''')
    for decision in ['if (thick<.003 || depth<.115)','if(width<.185 && fringe>.001)','if(width<.068)','if(cloud<.003)','if(basin>.001)','if(basin>.999)','if (p.z<1.142 || p.z>2.137)','if(range<3. || range>1681.)','if(p.z>1.472 || p.z<.147)']:
        edit(decision,'[branch] '+decision)
    return code

