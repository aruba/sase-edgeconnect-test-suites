import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_default_view_turn_on
]
class TestOSPFDefaultViewTurnOn(unittest.TestCase):
    """
    VXOA-44463:Verify some web elements are enabled after OSPF function is turned on.
    author: bdong
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_ospf_default_view_turn_on(self):
        self.step.genStep('Enable OSPF function.')
        ospf = ConfOspf()
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(False)
        time.sleep(2)
        en_ospf.set(True)
        
        self.step.genStep('Verify elements in title bar are enabled and displayed.')
        title_sec = ospf.be.icon(attr=ospf.el['icon title_sec']).xpath
        for key,val in ospf.be.dict_filter(ospf.el,['_hdr']).items():
            self.step.genStep("Verify '%s' is displayed." % val)
            tgt_el = ospf.be.auto_detect(element_type=key, ui_name=val, section=title_sec)
            assert_true(tgt_el.is_displayed() and tgt_el.is_enabled())
        
        self.step.genStep('Verify switch ospf is displayed and enabled.')
        assert_true(en_ospf.is_displayed() and en_ospf.is_enabled())
        
        self.step.genStep('Verify all elements in main page are enabled and displayed.')
        main_sec = ospf.be.icon(attr=ospf.el['icon main_sec']).xpath
        for key,val in ospf.be.dict_filter(ospf.el,['_ctn']).items():
            self.step.genStep("Verify '%s' is displayed." % val)
            tgt_el = ospf.be.auto_detect(element_type=key, ui_name=val, section=main_sec)
            if 'text ' in key:
                assert_true(tgt_el.is_displayed())
            else:
                assert_true(tgt_el.is_displayed() and tgt_el.is_enabled())
        
        self.step.genStep('Verify icon "{}" is displayed and disabled.'.format(ospf.el['text ospf_state_detail_ctn']))
        state_icon = ospf.be.icon(attr=ospf.el['icon ospf_state_details'])
        assert_true(state_icon.is_displayed())
        
        self.step.genStep('Enable redistribution for all routes')
        ospf.be.checkbox(ui_name=ospf.el['checkbox rbrto_ctn'], section=main_sec).set(True)
        ospf.be.checkbox(ui_name=ospf.el['checkbox rsrto_ctn'], section=main_sec).set(True)
        ospf.be.checkbox(ui_name=ospf.el['checkbox rlrto_ctn'], section=main_sec).set(True)
        
        self.step.genStep('Verify all elements for redistributing routes are right.')
        for filter_sec in [[' bgp_', ospf.el['checkbox rbrto_ctn']], ['spp_', ospf.el['checkbox rsrto_ctn']], ['lr_', ospf.el['checkbox rlrto_ctn']]]:
            for key,val in ospf.be.dict_filter(ospf.el,[filter_sec[0]]).items():
                self.step.genInfo("Verify '%s' is displayed and enabled." % val)
                tgt_el = ospf.be.auto_detect(element_type=key, ui_name=val, section=filter_sec[1])
                assert_true(tgt_el.is_displayed() and tgt_el.is_enabled())
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
