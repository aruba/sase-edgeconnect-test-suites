import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgshaper,
    pytest.mark.test_tgShpMinMaxBandwidthConvert,
    pytest.mark.skip()
]
class TestTemplateShaperDefView(unittest.TestCase):
    """
    sel-887:Verify the conversion in kbps/mbps when we update max/min bandwidth for inbound and outbound.
    Because of UI change, disable this case.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.tg.tb(index=self.tg.be.el['gms_templates_shaper']['table id'])
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def __config(self, sec_bd):
        self.step.genStep("Change max/min bandwidth")
        for n in range(1,11):
            self.tg.tb.select(row=str(n))
            self.tg.tb.set(value={self.el['table min_bw']:random.randint(1,100),self.el['table max_bw']:random.randint(1,100)})
        self.act_maxband = random.randint(1, self.def_maxband/1000)*1000
        self.tg.be.inputbox(ui_name=self.el['inputbox def_max_bw'], section=sec_bd).set(str(self.act_maxband) + '\ue007')
        
    def __verify(self, mbps=False):
        self.step.genStep("Verify max/min bandwidth")
        for row in self.tg.tb.data():
            exp_min = float(self.act_maxband * int(row[3]) / 100)
            act_min = float(row[4])
            exp_max = float(self.act_maxband * int(row[6]) / 100)
            act_max = float(row[7])
            if mbps:
                exp_min = exp_min/1000
                exp_max = exp_max/1000
            self.step.genInfo("ID:%s. exp_min:%s.  act_min:%s. exp_max:%s. act_max:%s." % (row[0],exp_min,act_min,exp_max,act_max))
            assert_equal(exp_min,act_min)
            assert_equal(exp_max,act_max)
        
    def test_tgShpMinMaxBandwidthConvert(self):
        temp = self.tg.el["link tn_shaper"]
        self.step.genStep("Switch to '%s' template" % temp)
        self.tg.switchTemplate(temp)
        self.el = el = self.tg.be.el['gms_templates_shaper']
        sec_inbd = self.tg.be.icon(attr=el['icon cmn_block'], num=1).xpath
        sec_outbd = self.tg.be.icon(attr=el['icon cmn_block'], num=3).xpath
        btn_inbd = self.tg.be.button(ui_name=el['button def_inbound'])
        btn_outbd = self.tg.be.button(ui_name=el['button def_outbound'])
        btn_inbd.click(1)
        
        self.tg.be.button(ui_name=el['button def_add_shaper']).click(0.5)
        test_data = [[sec_outbd, btn_outbd, 'outbound'], [sec_inbd, btn_inbd, 'inbound']]
        self.def_maxband = int(el['text def_maxband'])
        for td in test_data:
            self.step.genStep('Switch to "%s" direction.' % td[2])
            td[1].click(0.5)
            self.step.genStep("Verify the conversion in Kbps")
            self.__config(td[0])
            self.__verify()
            self.step.genStep("Verify the conversion in Mbps")
            self.tg.be.link(ui_name=self.el['link def_mbps'], section=td[0]).click(1)
            self.__config(td[0])
            self.__verify(mbps=True)    
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
