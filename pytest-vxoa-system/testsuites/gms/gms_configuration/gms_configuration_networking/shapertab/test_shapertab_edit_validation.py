import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_edit_validation
]
class TestShaperTabEditValidation(unittest.TestCase):
    """
    Verify the validations for WAN Traffic and Pass-Through Shaped Traffic after click edit
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.tree.select(self.appliance_1)
        self.menu = Menu()
        self.report = ShaperTab()
        self.common_el = self.report.be.el['common_element']
        self.report.vel=self.report.be.el['vxoa_conf_shaper']
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_ShaperTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=20)
        self.report.vtb = self.report.tb(table=self.edit_section)
        sec_outbd = self.report.be.icon(attr=self.report.vel['icon cmn_block'],num=2,ignore_hidden=True).xpath

        el = self.report.vel
        max_bw = int(str(applianceGet(RestURL.SCALARS)['maxWanBandwidth']))
        max_rbw = int(str(applianceGet(RestURL.SCALARS)['maxRxTargetBandwidth']))
        el['text err_sysmb_msg1'] = el['text err_sysmb_msg1'] % max_bw
        el['text err_sysmb_msg2'] = el['text err_sysmb_msg2'] % max_bw
        el['text err_ptmb_msg1'] = el['text err_ptmb_msg1'] % max_bw
        el['text err_ptmb_msg2'] = el['text err_ptmb_msg2'] % max_bw
        el['text err_rmb_msg1'] = el['text err_rmb_msg1'] % max_rbw
        self.step.genStep('Add a new shaper for inbound.')
        btn_inbd = self.report.be.button(ui_name=el['button def_inbound'],section=self.edit_section)
        btn_outbd = self.report.be.button(ui_name=el['button def_outbound'],section=self.edit_section)
        btn_inbd.click(0.5)
        self.report.be.button(ui_name=el['button def_add_shaper'],section=self.edit_section).click(0.5)
        self.report.be.checkbox(ui_name=el['checkbox edrc'], section=el['text title_drc']).set(True)
        
        self.step.genStep('Generate test data of negitive validation test for system max bandwidth for inbound.')
        inval_dt = []
        inval_sys = [[genRandomChar(length=1), el['text err_sysmb_msg1']]]
        inval_sys.append([1])
        inval_sys.append(['\ue003', el['text err_sysmb_msg1']])
        inval_sys.append([random.choice([0, max_bw+1]), el['text err_sysmb_msg2']])
        inval_sys.append([max_bw])
        sys_mb_in = self.report.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=self.edit_section, axes='following')
        inval_dt.append([sys_mb_in, inval_sys])
        
        self.step.genStep('Generate test data of negitive validation test for pass-through max bandwidth.')
        btn_outbd.click(0.5)
        inval_pt = [[genRandomChar(length=1), el['text err_ptmb_msg1']]]
        inval_pt.append([random.choice([0, max_bw])])
        inval_pt.append(['\ue007', el['text err_ptmb_msg1']])
        inval_pt.append([max_bw+1, el['text err_ptmb_msg2']])
        inval_pt.append([random.choice([0, max_bw])])
        pt_mb = self.report.be.inputbox(ui_name=el['text pass_through_shaped_traffic'], ignore_hidden=True, axes='following')
        inval_dt.append([pt_mb, inval_pt])
        
        self.step.genStep('Generate test data of negitive validation test for system max bandwidth.')
        sys_mb_out = self.report.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=sec_outbd, axes='following')
        inval_dt.append([sys_mb_out, [inval_sys[0]]+[[1, el['text err_sysmb_msg3'], '']]+inval_sys[2:]])
        close_section = self.report.be.icon(attr=self.report.el['icon close_dialog'],ignore_hidden=True).xpath
        btn_apply = self.report.be.button(ui_name=el['button apply'], section=close_section)
        btn_cancel = self.report.be.button(ui_name=el['button cancel'], section=close_section)
        btn_inbd.click(0.5)
        for bw in inval_dt:
            if inval_dt.index(bw) == 1:
                btn_outbd.click(1)
            for i in bw[1]:
                self.step.genStep('Input value "%s" to inputbox of max bandwidth.' % i[0])
                bw[0].loc.clear()
                for c in str(i[0]):
                    bw[0].loc.send_keys(c)
                if len(i) == 2:
                    self.step.genStep('Verify error message "%s" is given.' % i[1])
                    time.sleep(1.5)
                    assert_true(self.report.be.text(ui_name=i[1]).is_displayed())
                    self.step.genStep('Verify button apply is disabled and cancel is enabled.')
                    assert_true(btn_cancel.is_enabled())
                    assert_false(btn_apply.is_enabled())
                elif len(i) == 3:
                    self.step.genStep('Verify prompt message "%s" is given.' % i[1])
                    time.sleep(1.5)
                    assert_true(self.report.be.text(ui_name=i[1]).is_displayed())
                    self.step.genStep('Verify button apply is disabled and cancel is enabled.')
                    assert_true(btn_cancel.is_enabled())
                    assert_true(btn_apply.is_enabled())
                else:
                    self.step.genStep('Verify all error message is concealed.')
                    time.sleep(1.5)
                    assert_false(self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg']).is_displayed())
                    self.step.genStep('Verify buttons apply and cancel are enabled.')
                    assert_true(btn_cancel.is_enabled())
                    assert_true(btn_apply.is_enabled())
                    
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

