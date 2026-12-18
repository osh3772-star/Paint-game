from head import cranium,ears
from limbs import *
def build(k):
    body=Body(k)
    tex=cranium(body,k)
    ears(body,k)
    torso(body,k)
    arms(body,k)
    legs(body,k)
    data=body.save(tex)
    assert np.abs(data['v'][:,2].min())<.003
if __name__=='__main__':
    for k in sys.argv[1:] or players:build(k)

