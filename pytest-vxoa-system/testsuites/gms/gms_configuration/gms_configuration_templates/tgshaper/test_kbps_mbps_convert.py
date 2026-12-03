import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgshaper,
    pytest.mark.test_templateShaperKbpsMbpsConvert,
    pytest.mark.skip()
]
class TestTemplateShaperKbpsMbpsConvert(unittest.TestCase):
    """
    sel-886: Verify kbps - mbps conversion in the table for both inbound and outbound in shaper template.(Because of UI change, disable this case.)
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_templateShaperKbpsMbpsConvert(self):
        temp = self.tg.el["link tn_shaper"]
        self.step.genStep("Switch to '%s' template" % temp)
        self.tg.switchTemplate(temp)
        el = self.tg.be.el['gms_templates_shaper']
        sec_inbd = self.tg.be.icon(attr=el['icon cmn_block'], num=1).xpath
        sec_outbd = self.tg.be.icon(attr=el['icon cmn_block'], num=2).xpath
        btn_inbd = self.tg.be.button(ui_name=el['button def_inbound'])
        btn_outbd = self.tg.be.button(ui_name=el['button def_outbound'])
        btn_inbd.click(1)
        self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_inbd).click(0.5)
        
        test_data = [[sec_outbd, btn_outbd, 'outbound'], [sec_inbd, btn_inbd, 'inbound']]
        for td in test_data:
            self.step.genStep('Switch to "%s" direction.' % td[2])
            td[1].click(0.5)
            self.tg.be.link(ui_name=el['link def_kbps'], section=td[0]).click(2)
            self.step.genStep('Get kbps values in fields "%s" and "%s".' % (el['table min_bw_kbps'], el['table max_bw_kbps']))
            kbps_val = self.tg.tb.data(columns=[el['table min_bw_kbps'],el['table max_bw_kbps']])
            
            self.step.genStep('Click on "Mbps" link on top right corner of the table.')
            self.tg.be.link(ui_name=el['link def_mbps'], section=td[0]).click(2)
            
            self.step.genStep('Verify the Min/Max Bandwidth columns are updated.')
            act_hdr = sorted(self.tg.tb.header)
            exp_hdr_el = self.tg.be.dict_filter(el, ['table '])
            exp_hdr_el['table min_bw_kbps'] = el['text hdr_min_mbps']
            exp_hdr_el['table max_bw_kbps'] = el['text hdr_max_mbps']
            exp_hdr = sorted(exp_hdr_el.values())
            self.step.genInfo("Act_hdr: %s, exp_hdr: %s." % (act_hdr, exp_hdr))
            assert_equal(act_hdr, exp_hdr)
            
            self.step.genStep('Verify that units should be correctly calculated for all the computed fields (1024 kb = 1 MB).')
            act_val = [[float(val[0]), float(val[1])] for val in self.tg.tb.data(columns=[el['text hdr_min_mbps'],el['text hdr_max_mbps']])]
            exp_val = [[round(int(val[0])/1000.0, 2), round(int(val[1])/1000.0, 2)] for val in kbps_val]
            self.step.genInfo('Act_val: %s, exp_val: %s.' % (act_val, exp_val))
            assert_true(assertRecordsEqual(act_val, exp_val))
            
            self.step.genStep('Click on "Kbps" link on top right corner of the table')
            self.tg.be.link(ui_name=el['link def_kbps'], section=td[0]).click(2)
            
            self.step.genStep('Verify the Min/Max Bandwidth columns are updated.')
            act_hdr = sorted(self.tg.tb.header)
            exp_hdr = sorted(self.tg.be.dict_filter(el, ['table ']).values())
            self.step.genInfo("Act_hdr: %s, exp_hdr: %s." % (act_hdr, exp_hdr))
            assert_equal(act_hdr, exp_hdr)
            
            self.step.genStep('Verify that units should be correctly calculated for all the computed fields (1024 kb = 1 MB).')
            act_val = self.tg.tb.data(columns=[el['table min_bw_kbps'],el['table max_bw_kbps']])
            self.step.genInfo('Act_val: %s, exp_val: %s.' % (act_val, kbps_val))
            assert_true(assertRecordsEqual(act_val, kbps_val))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
