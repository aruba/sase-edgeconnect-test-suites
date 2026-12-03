import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.TestAppMgmtShaperAddDelDisEnableOutbd
]
class TestAppMgmtShaperAddDelDisEnableOutbd(unittest.TestCase):
    """
    sel-876:Verify shaper for outbound can be deleted, added, enabled and disabled.
    author:bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def __apply(self):
        #Verify buttons cancel and apply are all enabled.
        assert_true(self.btn_apply.is_enabled() and self.btn_cancel.is_enabled())
        #Click button apply and wait the waiting-dailog is invisable.
        self.btn_apply.click(0.2)
        self.shaper.waitWaitingDialogInvisiable()
        #Verify the successful message is given.
        assert_true(self.shaper.be.text(ui_name=self.shaper.el['text apply_success']).is_displayed())
        #Verify buttons cancel and apply are all disabled.
        assert_true(not self.btn_apply.is_enabled() and not self.btn_cancel.is_enabled())
        
    def test_AppMgmtShaperAddDelDisEnableOutbd(self):
        self.shaper = shaper = Shaper()
        el = shaper.el
        rest_wan = 'wan'
        wan = el['text interface_default']
        wan0 = el['text interface_wan0']
        sec_btn_ctn = shaper.be.icon(attr=el['icon btn_ctn']).xpath
        self.btn_apply = shaper.be.button(ui_name=el['button apply'], section=sec_btn_ctn)
        self.btn_cancel = shaper.be.button(ui_name=el['button cancel'], section=sec_btn_ctn)
        sec_outbd = shaper.be.icon(attr=el['icon cmn_block'], num=2).xpath
        shp_name = shaper.be.select(ui_name=el['select shaper_name'], section=sec_outbd)
        
        self.step.genStep('Verify shaper "%s" is enabled can not be disabled.' % wan)
        ckb_en_shp = shaper.be.checkbox(ui_name=el['checkbox enable_shaper'], section=sec_outbd, axes='preceding-sibling')
        assert_true(ckb_en_shp.value)
        assert_false(ckb_en_shp.is_enabled())
        
        self.step.genStep('Verify default shaper "%s" can not be deleted.' % wan)
        btn_del_shp = shaper.be.button(ui_name=el['button def_del_shaper'], section=sec_outbd)
        assert_false(btn_del_shp.is_enabled())
        
        self.step.genStep('Add a new shaper %s then cancel it.' % wan0)
        btn_add_shp = shaper.be.button(ui_name=el['button def_add_shaper'], section=sec_outbd)
        btn_add_shp.click(0.5)
        crt_shaper_sec = shaper.be.icon(attr=el['icon dialog_crt_shp_out']).xpath
        shaper.be.select(ui_name=el['select full_shaper_name'], section=crt_shaper_sec).set(wan0)
        shaper.be.button(ui_name=el['button add'], section=crt_shaper_sec).click(0.5)
        self.btn_cancel.click(0.5)
        self.step.genStep('Verify shaper "%s" is still exist  and shaper "%s" is canceld.' % (wan, wan0))
        assert_equal([wan], shp_name.options)
        
        self.step.genStep('Add new shaper "%s".' % wan0)
        btn_add_shp.click(0.5)
        shaper.be.select(ui_name=el['select full_shaper_name'], section=crt_shaper_sec).set(wan0)
        shaper.be.button(ui_name=el['button add'], section=crt_shaper_sec).click(0.5)
        self.__apply()
        
        self.step.genStep('Verify they can be added successful through checking web UI and rest URL.')
        assert_equal([wan, wan0], shp_name.options)
        assert_equal(wan0, shp_name.value)
        rest_shp = getShaperByRestURL()
        assert_true({} != rest_shp[rest_wan])
        assert_true({} != rest_shp[wan0])
        
        self.step.genStep('Verify the new shaper is enabled by default.')
        assert_true(ckb_en_shp.value)
        
        self.step.genStep('Verify button for adding shaper is disabled.')
        assert_false(btn_add_shp.is_enabled())
        
        self.step.genStep('Switch to shaper %s and click check box "%s", verify the check box is False.' % (wan0, el['checkbox enable_shaper']))
        shp_name.set(wan0)
        ckb_en_shp.click(0.3)
        assert_false(ckb_en_shp.value)
        
        self.step.genStep('Click button cancel and verify the value of check boxes "%s" for all shaper are right through checking UI and rest url.' % el['checkbox enable_shaper'])
        self.btn_cancel.click(0.2)
        shp_name.set(wan)
        assert_true(ckb_en_shp.value)
        shp_name.set(wan0)
        assert_true(ckb_en_shp.value)
        assert_equal([wan, wan0], shp_name.options)
        rest_shp = getShaperByRestURL()
        assert_true({} != rest_shp[rest_wan])
        assert_true({} != rest_shp[wan0])
        
        self.step.genStep('Click check box "%s" and apply, verify the value of check boxes "%s" for all shaper are right through checking UI and rest url.' % (el['checkbox enable_shaper'], el['checkbox enable_shaper']))
        ckb_en_shp.click(0.3)
        self.__apply()
        shp_name.set(wan0)
        assert_false(ckb_en_shp.value)
        shp_name.set(wan)
        assert_true(ckb_en_shp.value)
        rest_shp = getShaperByRestURL()
        assert_true(rest_shp[rest_wan]['enable'])
        assert_false(rest_shp[wan0]['enable'])
        
        self.step.genStep('Delete shaper %s and cancel, verify all the setting is canceled through checking web UI and REST URL.' % wan0)
        shp_name.set(wan0)
        btn_del_shp.click(0.5)
        del_shaper_sec = shaper.be.icon(attr=el['icon dialog_del_shp_out']).xpath
        shaper.be.button(ui_name=el['button delete'], section=del_shaper_sec).click(0.5)
        self.btn_cancel.click()
        shp_name.set(wan0)
        assert_false(ckb_en_shp.value)
        shp_name.set(wan)
        assert_true(ckb_en_shp.value)
        rest_shp = getShaperByRestURL()
        assert_true(rest_shp[rest_wan]['enable'])
        assert_false(rest_shp[wan0]['enable'])
        
        self.step.genStep('Delete shaper %s and apply, verify the shaper is deleted through checking web UI and REST URL.' % wan0)
        shp_name.set(wan0)
        btn_del_shp.click(0.5)
        shaper.be.button(ui_name=el['button delete'], section=del_shaper_sec).click(0.5)
        self.__apply()
        rest_shp = getShaperByRestURL()
        assert_equal({}, rest_shp[wan0])
        assert_true({} != rest_shp[rest_wan])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Delete all outbound shaper in cli.')
            spsession = session.Appliance(ApMgmGlobals.getAppliance())
            cmd_wan0 = 'no shaper outbound %s' % self.shaper.el['text interface_wan0']
            spsession.execute(cmd_wan0)
            spsession.execute('write memory')
            spsession.close()
            Sel().quit()

