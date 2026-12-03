import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.test_shaper_min_max_bandwidth_convert
]
class TestShaperMinMaxBandwidthConvert(unittest.TestCase):
    """
    sel-13 & sel-854: Verify the conversion in kbps/mbps when we update max/min bandwidth for both outbound and inbound.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def __config(self, sec_bd):
        self.step.genStep("Change max/min bandwidth")
        for n in range(1,11):
            self.shaper.tb.select(row=str(n))
            self.shaper.tb.set(value={self.shaper.el['table hdr_min_mb']:random.randint(1,100),self.shaper.el['table hdr_max_mb']:random.randint(1,100)})
        self.act_maxband = random.randint(1, self.def_maxband/1000)*1000
        self.shaper.be.inputbox(ui_name=self.shaper.el['inputbox def_wan_max_bw'], section=sec_bd).set(str(self.act_maxband) + '\ue007')
        
    def __verify(self, mbps=False):
        self.step.genStep("Verify max/min bandwidth")
        for row in self.shaper.tb.data():
            exp_min = float(self.act_maxband * int(row[3]) / 100)
            act_min = float(row[5].replace(',',''))
            exp_max = float(self.act_maxband * int(row[7]) / 100)
            act_max = float(row[9].replace(',',''))
            if mbps:
                exp_min = exp_min/1000
                exp_max = exp_max/1000
            self.step.genInfo("ID:%s. exp_min:%s.  act_min:%s. exp_max:%s. act_max:%s." % (row[0],exp_min,act_min,exp_max,act_max))
            assert_equal(exp_min,act_min)
            assert_equal(exp_max,act_max)
    
    def test_ShaperMinMaxBandwidthConvert(self):
        self.shaper = Shaper()
        el = self.shaper.el
        sec_outbd = self.shaper.be.icon(attr=el['icon cmn_block'], num=2).xpath
        sec_inbd = self.shaper.be.icon(attr=el['icon cmn_block']).xpath
        btn_inbd = self.shaper.be.button(ui_name=el['button def_inbound'])
        btn_outbd = self.shaper.be.button(ui_name=el['button def_outbound'])
        btn_inbd.click(0.5)
        self.shaper.be.button(ui_name=el['button def_add_shaper']).click(0.5)
        test_data = [[sec_outbd, btn_outbd, 'outbound'], [sec_inbd, btn_inbd, 'inbound']]
        self.def_maxband = applianceGet(RestURL.SCALARS)['maxWanBandwidth']
        for td in test_data:
            self.step.genStep('Switch to "%s" direction.' % td[2])
            td[1].click(0.5)
            self.step.genStep("Verify the conversion in Kbps")
            self.__config(td[0])
            self.__verify()
            self.step.genStep("Verify the conversion in Mbps")
            self.shaper.be.link(ui_name=self.shaper.el['link def_mbps'], section=td[0]).click(1)
            self.__config(td[0])
            self.__verify(mbps=True)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
