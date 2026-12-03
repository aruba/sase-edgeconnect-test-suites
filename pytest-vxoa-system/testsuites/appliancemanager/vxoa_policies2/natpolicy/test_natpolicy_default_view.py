import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_default_view
]
class TestNATPolicyDefaultView(unittest.TestCase):
    """
    Verify the default view of 'NAT Policy' page is right.
    author: bdong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
            
    def test_natpolicy_default_view(self):
        nat = Nat()
        natel = dict(list(nat.ens.items())+list(nat.el.items()))
        title_els = list(nat.be.dict_filter(natel, ' title').items())
        title_sec = nat.be.icon(attr=natel['icon ttl_sec']).xpath
        els_status = []
        for key, val in title_els:
            title_el = nat.be.auto_detect(element_type=key, ui_name=val, section=title_sec)
            self.step.genStep('Verify web element "%s" is displayed.' % val)
            assert_true(title_el.is_displayed())
            els_status.append(title_el.is_enabled())
        self.step.genStep('Verify status of web elements in title section are right.')
        assert_equal([True, True, True], els_status)
        
        self.step.genStep('Verify text "%s" is displayed.' % natel['text widget_nat'])
        spn_nat = nat.be.text(ui_name=natel['text widget_nat'], section=nat.be.icon(attr=natel['icon link_div']).xpath)
        assert_true(spn_nat.is_displayed())
        
        for text_sec in [natel['checkbox nat_inbound'], natel['checkbox nat_outbound']]:
            self.step.genStep('Verfiy checkbox of "%s" is displayed and enabled.' % text_sec)
            cbx_bound = nat.be.checkbox(ui_name=text_sec, axes='following-sibling')
            assert_true(cbx_bound.is_displayed())
            assert_true(cbx_bound.is_enabled())
            
        self.step.genStep('Verify checkbox and selector for "NAT All Inbound" and "NAT All Outbound" is enabled and displayed.')
        for elt in [nat.be.text(ui_name=natel['select nat_ip'], section=natel['checkbox nat_inbound'], axes='following-sibling'),
                    nat.be.text(ui_name=natel['select nat_ip'], section=natel['checkbox nat_inbound'], axes='following-sibling', num=2),
                    nat.be.icon(attr=natel['icon slt_natipin']),
                    nat.be.icon(attr=natel['icon slt_natipout']),
                    nat.be.text(ui_name=natel['checkbox fallback'], section=natel['checkbox nat_inbound'], axes='following-sibling'), 
                    nat.be.text(ui_name=natel['checkbox fallback'], section=natel['checkbox nat_inbound'], axes='following-sibling', num=2),
                    nat.be.icon(attr=natel['icon cbx_fbin']),
                    nat.be.icon(attr=natel['icon cbx_fbout']),]:
            assert_true(elt.is_displayed() and elt.is_enabled())
        
        ctn_sec = nat.be.icon(attr=natel['icon ctn_sec']).xpath
        self.step.genStep('Verify button "+" and its text "%s" are displayed and enabled.' % natel['text def_adv_set'])
        for elt in [nat.be.icon(attr=natel['icon adv_btn'], section=ctn_sec), nat.be.text(ui_name=natel['text def_adv_set'], section=ctn_sec)]:
            assert_true(elt.is_displayed() and elt.is_enabled())
        
        apply_sec = nat.be.icon(attr=natel['icon ctn_apply']).xpath
        for btn in [natel['button def_apply'], natel['button def_cancel']]:
            self.step.genStep('Verify button "%s" is dispalyed and disabled.' % btn)
            btn_el = nat.be.button(ui_name=btn, section=apply_sec)
            assert_true(btn_el.is_displayed() and (not btn_el.is_enabled()))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        

        
