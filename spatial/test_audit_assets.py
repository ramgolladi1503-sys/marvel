import json
import struct
import unittest
from audit_assets import inspect_glb

def fixture(indices=(0,1,2)):
    positions=struct.pack('<9f',0,0,0,1,0,0,0,1,0)
    data=positions+struct.pack('<3H',*indices)+b'\0\0'
    doc={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(data)}],
         'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':36},
                        {'buffer':0,'byteOffset':36,'byteLength':6}],
         'accessors':[{'bufferView':0,'componentType':5126,'count':3,'type':'VEC3'},
                      {'bufferView':1,'componentType':5123,'count':3,'type':'SCALAR'}],
         'meshes':[{'primitives':[{'attributes':{'POSITION':0},'indices':1}]}],
         'nodes':[{'mesh':0}],'scenes':[{'nodes':[0]}],'scene':0}
    text=json.dumps(doc,separators=(',',':')).encode()
    text+=b' '*((-len(text))%4)
    length=12+8+len(text)+8+len(data)
    return (struct.pack('<4sII',b'glTF',2,length)+struct.pack('<II',len(text),0x4e4f534a)
            +text+struct.pack('<II',len(data),0x004e4942)+data)

class AuditTests(unittest.TestCase):
    def test_triangle(self):
        r=inspect_glb(fixture())
        self.assertEqual(r['triangles'],1)
        self.assertEqual(r['positionBoundsLocal'],[[0,0,0],[1,1,0]])
    def test_out_of_range_index(self):
        with self.assertRaisesRegex(ValueError,'Index outside'):
            inspect_glb(fixture((0,1,3)))
    def test_truncated_header(self):
        with self.assertRaisesRegex(ValueError,'Invalid GLB'):
            inspect_glb(fixture()[:-1])
if __name__=='__main__':unittest.main()
