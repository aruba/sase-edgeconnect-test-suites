import pytest
from api.common.apmgm_dependency import *
from api.common.appliancerestsession import RestURL,applianceGet
import pdb

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.TestAppMgmtConfShaperDefViewInbd
]
class TestAppMgmtConfShaperDefViewInbd(unittest.TestCase):
    """
    Verify the default view of inbound Shaper page.
    author:bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_AppMgmtConfShaperDefViewInbd(self):
        shaper = Shaper()
        el = shaper.el
        
        self.step.genStep('Click button "%s" to switch to inbound mode.' % el['button def_inbound'])
        sec_shp_ctn = shaper.be.icon(attr=el['icon shaper_ctn']).xpath
        btn_inbd = shaper.be.button(ui_name=el['button def_inbound'])
        btn_inbd.click(0.5)
        
        self.step.genStep('Verify title "%s" is displayed and enabled.' % el['text title'])
        tl_sec = shaper.be.icon(attr=el['icon title_section']).xpath
        big_title = shaper.be.text(ui_name=el['text title'], section=tl_sec)
        assert_true(big_title.is_enabled() and big_title.is_displayed())
        
        self.step.genStep('Verify help icon "%s" is displayed and enabled.' % el['text help_icon'])
        hp_sec = shaper.be.icon(attr=el['icon help_section']).xpath
        help_icon = shaper.be.text(ui_name=el['text help_icon'], section=hp_sec)
        assert_true(help_icon.is_enabled() and help_icon.is_displayed())
        
        self.step.genStep('Verify link "%s" is displayed and enabled.' % el['link widget_qos'])
        lk_sec = shaper.be.icon(attr=el['icon link_section']).xpath
        link_qos = shaper.be.link(ui_name=el['link widget_qos'], section=lk_sec)
        assert_true(link_qos.is_enabled() and link_qos.is_displayed())
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % el['button def_inbound'])
        assert_true(btn_inbd.is_enabled() and btn_inbd.is_displayed())
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % el['button def_outbound'])
        btn_outbd = shaper.be.button(ui_name=el['button def_outbound'])
        assert_true(btn_outbd.is_enabled() and btn_outbd.is_displayed())
        
        self.step.genStep('Verify selector for shaper name is displayed and enabled.')
        shp_name = shaper.be.select(ui_name=el['select shaper_name'])
        assert_true(shp_name.is_enabled() and shp_name.is_displayed())
        
        btn_del_shp = shaper.be.button(ui_name=el['button def_del_shaper'])
        if shp_name.options == []:
            self.step.genStep('Verify default text "%s" is displayed.' % el['text no_shaper_inbound'])
            assert_true(shaper.be.text(ui_name=el['text no_shaper_inbound']).is_displayed())
            self.step.genStep('Verify button "%s" is displayed and disabled.' % el['button def_del_shaper'])
            assert_true(btn_del_shp.is_displayed() and (not btn_del_shp.is_enabled()))
        else:
            self.step.genStep('Verify button "%s" is displayed and enabled.' % el['button def_del_shaper'])
            assert_true(btn_del_shp.is_displayed() and btn_del_shp.is_enabled())
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % el['button def_add_shaper'])
        add_shp = shaper.be.button(ui_name=el['button def_add_shaper'])
        assert_true(add_shp.is_enabled() and add_shp.is_displayed())
        
        self.step.genStep('Verify title "%s" is displayed and enabled.' % el['text title_drc'])
        tl_drc = shaper.be.text(ui_name=el['text title_drc'], section=sec_shp_ctn)
        assert_true(tl_drc.is_enabled() and tl_drc.is_displayed())
        
        self.step.genStep('Verify check box "%s" is displayed and enabled.' % el['checkbox edrc'])
        ckb_edrc = shaper.be.checkbox(ui_name=el['checkbox edrc'], section=sec_shp_ctn)
        assert_true(ckb_edrc.is_enabled() and ckb_edrc.is_displayed())
        
        self.step.genStep('Verify buttons "%s" and "%s" are dispalyed and disabled.' % (el['button apply'], el['button cancel']))
        sec_btn_ctn = shaper.be.icon(attr=el['icon btn_ctn']).xpath
        btn_apply = shaper.be.button(ui_name=el['button apply'], section=sec_btn_ctn)
        btn_cancel = shaper.be.button(ui_name=el['button cancel'], section=sec_btn_ctn)
        assert_true((not btn_apply.is_enabled()) and btn_apply.is_displayed())
        assert_true((not btn_cancel.is_enabled()) and btn_cancel.is_displayed())
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
