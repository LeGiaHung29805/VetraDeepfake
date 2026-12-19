import unittest, tempfile, csv, json
from pathlib import Path
from unittest.mock import patch
import numpy as np
import cache_parts as writer
import cache_reader as reader

class CacheTest(unittest.TestCase):
    @patch.object(reader,'CLIPS',6)
    def test_lossless(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            (base/'metadata.json').touch()
            def prepare(meta,dest,copy):
                with (dest/'manifest.csv').open('w',newline='') as f:
                    w=csv.writer(f)
                    w.writerow('clip_id path group_id split y_v y_a'.split())
                    for i in range(6):w.writerow([str(i),str(i),str(i),'train',0,i%2])
                return {'manifest_sha256':writer.MANIFEST}
            def extract(p):
                i=int(p.name)
                return [i,2,3,4],str(i),np.full((2,256,256,3),i,np.uint8),np.full((1,64600),i/7,np.float32)
            with patch.object(writer,'prepare',prepare),patch.object(writer,'extract',extract):
                for part in range(3):writer.build(base,base,part)
            for j,channel in enumerate(['metadata','video','audio']):
                ix,arrays=reader.restore(base,base/'stage',channel)
                self.assertEqual([r['clip_id'] for r in ix['items']],list('012345'))
                for i in arrays:
                    np.testing.assert_array_equal(arrays[i],extract(Path(i))[(0,2,3)[j]])
                del arrays
            path=next(base.glob('*-audio.z'))
            path.write_bytes(writer.zlib.compress(b'bad'))
            with self.assertRaises(ValueError):reader.restore(base,base/'fresh','audio')
            path=base/'vetra-2fps-1.json'
            ix=json.loads(path.read_text())
            ix['fps']=5
            path.write_text(json.dumps(ix))
            with self.assertRaises(ValueError):reader.restore(base,base/'stage','metadata')
            path.unlink()
            with self.assertRaises(ValueError):reader.restore(base,base/'stage','metadata')

if __name__=='__main__':unittest.main()
