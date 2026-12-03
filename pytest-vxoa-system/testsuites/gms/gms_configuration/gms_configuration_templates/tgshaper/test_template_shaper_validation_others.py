import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgshaper,
    pytest.mark.test_tmpShaperNegOthers,
    pytest.mark.skip()
]
class TestTmpShaperNegOthers(unittest.TestCase):
    """
    sel-888:Verify the validations for WAN Traffic and Pass-Through Shaped Traffic for inbound and outbound.
    Because of UI change, disable this case.
    author:bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.tg.tb(index=self.tg.be.el['gms_templates_shaper']['table id'])
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_TmpShaperNegOthers(self):
        temp = self.tg.el["link tn_shaper"]
        self.step.genStep("Switch to '%s' template" % temp)
        self.tg.switchTemplate(temp)
        self.el = el = self.tg.be.el['gms_templates_shaper']
        sec_inbd = self.tg.be.icon(attr=el['icon cmn_block'], num=1).xpath
        sec_drc = self.tg.be.icon(attr=el['icon cmn_block'], num=2).xpath
        sec_outbd = self.tg.be.icon(attr=el['icon cmn_block'], num=3).xpath
        
        self.step.genStep('Add a new shaper for inbound.')
        btn_inbd = self.tg.be.button(ui_name=el['button def_inbound'])
        btn_outbd = self.tg.be.button(ui_name=el['button def_outbound'])
        btn_inbd.click(1)
        self.tg.be.button(ui_name=el['button def_add_shaper']).click(0.5)
        
        self.step.genStep('Generate test data of negitive validation test for system max bandwidth for inbound.')
        inval_dt = []
        inval_sys = [[genRandomChar(length=1), el['text err_sysmb_msg1']]]
        inval_sys.append([0, el['text err_sysmb_msg2']])
        inval_sys.append([int(el['text def_maxband'])+1000])
        sys_mb_in = self.tg.be.inputbox(ui_name=el['inputbox def_max_bw'], section=sec_inbd, axes='following')
        inval_dt.append([sys_mb_in, inval_sys])
        
        self.step.genStep('Generate test data of negitive validation test for "Inbound Bandwidth Limit".')
        inval_r = [[genRandomChar(length=1), el['text err_rmb_msg1']]]
        inval_r.append([random.choice([1, 9999999])])
        inval_r.append(['\ue007', el['text err_rmb_msg1']])
        inval_r.append([0, el['text err_rmb_msg2']])
        inval_r.append([random.choice([1, 9999999])])
        r_mb = self.tg.be.inputbox(ui_name=el['inputbox inbound_limit'], section=sec_drc)
        inval_dt.append([r_mb, inval_r])
        self.tg.be.checkbox(ui_name=el['checkbox enable_drc'], section=sec_drc).set(True)
        r_mb.set(1)
        
        self.step.genStep('Generate test data of negitive validation test for pass-through max bandwidth.')
        btn_outbd.click(0.5)
        inval_pt = [[genRandomChar(length=1), el['text err_ptmb_msg1']]]
        inval_pt.append([random.choice([0, int(el['text def_maxband'])+1000])])
        inval_pt.append([random.choice([0, int(el['text def_maxband'])+1000])])
        pt_mb = self.tg.be.inputbox(ui_name=el['text pass_through_shaped_traffic'], ignore_hidden=True, axes='following')
        inval_dt.append([pt_mb, inval_pt])
        
        self.step.genStep('Generate test data of negitive validation test for system max bandwidth for outbound.')
        inval_sys = [[genRandomChar(length=1), el['text err_sysmb_msg1']]]
        inval_sys.append([1, el['text err_sysmb_msg3'], ''])
        inval_sys.append([0, el['text err_sysmb_msg2']])
        inval_sys.append([int(el['text def_maxband'])+1000, el['text err_sysmb_msg3'], ''])
        sys_mb_out = self.tg.be.inputbox(ui_name=el['inputbox def_max_bw'], section=sec_outbd, axes='following')
        inval_dt.append([sys_mb_out, inval_sys])
        
        sec_btn_ctn = self.tg.be.icon(attr=self.tg.be.el['gms_templates']['icon tmp_btn_grp']).xpath
        btn_save = self.tg.be.button(ui_name=self.tg.be.el['gms_templates']['button save'], section=sec_btn_ctn)
        btn_saveas = self.tg.be.button(ui_name=self.tg.be.el['gms_templates']['button saveas'], section=sec_btn_ctn)
        btn_inbd.click(0.5)
        time.sleep(8)
        for bw in inval_dt:
            if inval_dt.index(bw) == 2:
                btn_outbd.click(0.5)
            for i in bw[1]:
                self.step.genStep('Input value "%s" to inputbox of max bandwidth.' % i[0])
                bw[0].set(i[0])
                time.sleep(1.5)
                if len(i) == 2:
                    self.step.genStep('Verify error message "%s" is given.' % i[1])
                    assert_true(self.tg.be.text(ui_name=i[1]).is_displayed())
                    self.step.genStep('Verify buttons save and saveas are disabled.')
                    assert_false(btn_save.is_enabled())
                    assert_false(btn_saveas.is_enabled())
                elif len(i) == 3:
                    self.step.genStep('Verify prompt message "%s" is given.' % i[1])
                    assert_true(self.tg.be.text(ui_name=i[1]).is_displayed())
                    self.step.genStep('Verify buttons save and saveas are enabled.')
                    assert_true(btn_save.is_enabled())
                    assert_true(btn_saveas.is_enabled())
                else:
                    self.step.genStep('Verify all error message is concealed.')
                    assert_false(self.tg.be.icon(attr=self.tg.be.el['common_element']['icon global_msg']).is_displayed())
                    self.step.genStep('Verify buttons save and saveas are enabled.')
                    assert_true(btn_save.is_enabled())
                    assert_true(btn_saveas.is_enabled())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

