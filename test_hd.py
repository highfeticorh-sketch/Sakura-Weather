import unittest
import struct
import zlib
from dpi import fit_scale
from weather_icons import make_icon

class HDTests(unittest.TestCase):
    def test_native_sizes(self):
        self.assertEqual(fit_scale(96,1920,1040),1)
        self.assertEqual(fit_scale(144,2560,1400),1.5)
        self.assertEqual(fit_scale(192,3840,2120),2)
    def test_fit(self):
        s=fit_scale(192,1920,1040)
        self.assertLessEqual(660*s,1040-76)
        self.assertLessEqual(520*s,1920-40)
    def test_icon_aa(self):
        for kind in ('sun','moon','cloud','partly','rain','storm','snow','fog'):
            png=make_icon(kind,64)
            self.assertEqual(png[:8],b'\x89PNG\r\n\x1a\n')
            self.assertEqual(struct.unpack('>II',png[16:24]),(64,64))
            pos=8
            data=b''
            while pos<len(png):
                n=struct.unpack('>I',png[pos:pos+4])[0]
                t=png[pos+4:pos+8]
                body=png[pos+8:pos+8+n]
                self.assertEqual(zlib.crc32(t+body)&0xffffffff,struct.unpack('>I',png[pos+8+n:pos+12+n])[0])
                if t==b'IDAT': data+=body
                pos+=12+n
            rows=zlib.decompress(data)
            alphas=[rows[y*257+1+x*4+3] for y in range(64) for x in range(64)]
            self.assertTrue(any(0<a<255 for a in alphas))
            self.assertIn(255,alphas)

if __name__=='__main__':
    unittest.main()
