import openvino as ov
c=ov.Core()
for d in ('text_encoder','unet','vae_encoder','vae_decoder'):
    m=c.read_model(f'/home/user/mythos/build/paint/model/{d}/openvino_model.xml'); print(d,[ (i.get_any_name(),i.get_partial_shape(),i.get_element_type()) for i in m.inputs],[ (i.get_any_name(),i.get_partial_shape()) for i in m.outputs][:3])
