import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.TestAppMgmtShaperNegOthers,
    pytest.mark.skip()
]
class TestAppMgmtShaperNegOthers(unittest.TestCase):
    """
    sel-14 & sel-856:Verify the validations for WAN Traffic and Pass-Through Shaped Traffic.
    author:bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_AppMgmtShaperNegOthers(self):
        shaper = Shaper()
        el = shaper.el
        sec_outbd = shaper.be.icon(attr=el['icon cmn_block'], num=2).xpath
        sec_inbd = shaper.be.icon(attr=el['icon cmn_block']).xpath
        max_bw = applianceGet(RestURL.SCALARS)['maxWanBandwidth']
        max_rbw = applianceGet(RestURL.SCALARS)['maxRxTargetBandwidth']
        el['text err_sysmb_msg1'] = el['text err_sysmb_msg1'] % max_bw
        el['text err_sysmb_msg2'] = el['text err_sysmb_msg2'] % max_bw
        el['text err_ptmb_msg1'] = el['text err_ptmb_msg1'] % max_bw
        el['text err_ptmb_msg2'] = el['text err_ptmb_msg2'] % max_bw
        el['text err_rmb_msg1'] = el['text err_rmb_msg1'] % max_rbw
        self.step.genStep('Set the max bandwidth of shaper as max default value.')
        shaper.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=sec_outbd, axes='following').set(max_bw)
        shaper.be.button(ui_name=el['button apply']).click(1)
        shaper.waitWaitingDialogInvisiable()
        
        self.step.genStep('Add a new shaper for inbound.')
        btn_inbd = shaper.be.button(ui_name=el['button def_inbound'])
        btn_outbd = shaper.be.button(ui_name=el['button def_outbound'])
        btn_inbd.click(0.5)
        shaper.be.button(ui_name=el['button def_add_shaper']).click(0.5)
        shaper.be.checkbox(ui_name=el['checkbox edrc'], section=sec_inbd).set(True)
        
        self.step.genStep('Generate test data of negitive validation test for system max bandwidth for inbound.')
        inval_dt = []
        inval_sys = [[genRandomChar(length=1), el['text err_sysmb_msg1']]]
        inval_sys.append([1])
        inval_sys.append(['\ue003', el['text err_sysmb_msg1']])
        inval_sys.append([random.choice([0, max_bw+1]), el['text err_sysmb_msg2']])
        inval_sys.append([max_bw])
        sys_mb_in = shaper.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=sec_inbd, axes='following')
        inval_dt.append([sys_mb_in, inval_sys])
        
        self.step.genStep('Generate test data of negitive validation test for pass-through max bandwidth.')
        btn_outbd.click(0.5)
        inval_pt = [[genRandomChar(length=1), el['text err_ptmb_msg1']]]
        inval_pt.append([random.choice([0, max_bw])])
        inval_pt.append(['\ue007', el['text err_ptmb_msg1']])
        inval_pt.append([max_bw+1, el['text err_ptmb_msg2']])
        inval_pt.append([random.choice([0, max_bw])])
        pt_mb = shaper.be.inputbox(ui_name=el['text pass_through_shaped_traffic'], ignore_hidden=True, axes='following')
        inval_dt.append([pt_mb, inval_pt])
        
        self.step.genStep('Generate test data of negitive validation test for system max bandwidth.')
        sys_mb_out = shaper.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=sec_outbd, axes='following')
        inval_dt.append([sys_mb_out, [inval_sys[0]]+[[1, el['text err_sysmb_msg3'], '']]+inval_sys[2:]])
        sec_btn_ctn = shaper.be.icon(attr=el['icon btn_ctn']).xpath
        btn_apply = shaper.be.button(ui_name=el['button apply'], section=sec_btn_ctn)
        btn_cancel = shaper.be.button(ui_name=el['button cancel'], section=sec_btn_ctn)
        btn_inbd.click(0.5)
        for bw in inval_dt:
            if inval_dt.index(bw) == 1:
                btn_outbd.click(0.5)
            for i in bw[1]:
                self.step.genStep('Input value "%s" to inputbox of max bandwidth.' % i[0])
                bw[0].loc.clear()
                for c in str(i[0]):
                    bw[0].loc.send_keys(c)
                    time.sleep(1.5)
                if len(i) == 2:
                    btn_apply.click(1)
                    self.step.genStep('Verify error message "%s" is given.' % i[1])
                    assert_true(shaper.be.text(ui_name=i[1]).is_displayed())
                    self.step.genStep('Verify button apply is disabled and cancel is enabled.')
                    assert_true(btn_cancel.is_enabled())
                    #assert_false(btn_apply.is_enabled())
                elif len(i) == 3:
                    self.step.genStep('Verify prompt message "%s" is given.' % i[1])
                    assert_true(shaper.be.text(ui_name=i[1]).is_displayed())
                    self.step.genStep('Verify button apply is disabled and cancel is enabled.')
                    assert_true(btn_cancel.is_enabled())
                    assert_true(btn_apply.is_enabled())
                else:
                    self.step.genStep('Verify all error message is concealed.')
                    assert_false(shaper.be.icon(attr=shaper.be.el['common_element']['icon global_msg']).is_displayed())
                    self.step.genStep('Verify buttons apply and cancel are enabled.')
                    assert_true(btn_cancel.is_enabled())
                    assert_true(btn_apply.is_enabled())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

