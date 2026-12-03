import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.TestAppMgmtShaperAddDelDisEnableInbd
]
class TestAppMgmtShaperAddDelDisEnableInbd(unittest.TestCase):
    """
    sel-859:Verify shaper for inbound can be deleted, added, enabled and disabled.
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
        #assert_true(self.shaper.be.text(ui_name=self.shaper.el['text apply_success']).is_displayed())
        #Verify buttons cancel and apply are all disabled.
        assert_true(not self.btn_apply.is_enabled() and not self.btn_cancel.is_enabled())
    
    def __delInbdShaper(self):
        spsession = session.Appliance(ApMgmGlobals.getAppliance())
        cmd_wan0 = 'no shaper inbound wan0'
        cmd_wan = 'no shaper inbound wan'
        spsession.execute(cmd_wan0)
        spsession.execute(cmd_wan)
        spsession.execute('write memory')
        spsession.close()
        
    def test_AppMgmtShaperAddDelDisEnableInbd(self):
        self.step.genStep('Delete all inbound shaper in cli.')
        self.__delInbdShaper()
        
        self.shaper = shaper = Shaper()
        el = shaper.el
        rest_wan = 'wan'
        wan = el['text interface_default']
        wan0 = el['text interface_wan0']
        sec_btn_ctn = shaper.be.icon(attr=el['icon btn_ctn']).xpath
        self.btn_apply = shaper.be.button(ui_name=el['button apply'], section=sec_btn_ctn)
        self.btn_cancel = shaper.be.button(ui_name=el['button cancel'], section=sec_btn_ctn)
        
        self.step.genStep('Add a new shaper for inbound.')
        btn_inbd = shaper.be.button(ui_name=el['button def_inbound'])
        btn_inbd.click(2)
        btn_add_shp = shaper.be.button(ui_name=el['button def_add_shaper'])
        btn_add_shp.click(2)
        self.__apply()
        
        self.step.genStep('Verify new shaper is added through checking UI.')
        sec_inbd = shaper.be.icon(attr=el['icon cmn_block']).xpath
        assert_true(shaper.be.icon(attr=el['icon table_ctn'], section=sec_inbd).is_displayed())
        shp_name = shaper.be.select(ui_name=el['select shaper_name'], section=sec_inbd)
        assert_equal(wan, shp_name.value)
        
        self.step.genStep('Verify new shaper is added through checking REST URL.')
        rest_shp = getShaperByRestURL(direction='inbound')
        assert_true({} != rest_shp[rest_wan])
        
        self.step.genStep('Verify the new shaper is enabled by default.')
        sec_inbd = shaper.be.icon(attr=el['icon cmn_block']).xpath
        ckb_en_shp = shaper.be.checkbox(ui_name=el['checkbox enable_shaper'], section=sec_inbd, axes='preceding-sibling')
        assert_true(ckb_en_shp.value)
        
        self.step.genStep('Add a new shaper %s then cancel it.' % wan0)
        btn_add_shp.click(2)
        crt_shaper_sec = shaper.be.icon(attr=el['icon dialog_crt_shp']).xpath
        shaper.be.button(ui_name=el['button add'], section=crt_shaper_sec).click(2)
        self.btn_cancel.click(2)
        
        self.step.genStep('Verify shaper "%s" is still exist  and shaper "%s" is canceld.' % (wan, wan0))
        assert_equal([wan], shp_name.options)
        
        self.step.genStep('Add new shaper "%s".' % wan0)
        btn_add_shp.click(2)
        shaper.be.select(ui_name=el['select shaper_name'], section=crt_shaper_sec).set(wan0)
        shaper.be.button(ui_name=el['button add'], section=crt_shaper_sec).click(2)
        self.__apply()
        
        self.step.genStep('Verify they can be added successful through checking web UI and rest URL.')
        assert_equal([wan, wan0], shp_name.options)
        assert_equal(wan0, shp_name.value)
        rest_shp = getShaperByRestURL(direction='inbound')
        assert_true({} != rest_shp[rest_wan])
        assert_true({} != rest_shp[wan0])
        
        self.step.genStep('Verify the new shaper is enabled by default.')
        assert_true(ckb_en_shp.value)
        
        self.step.genStep('Verify button for adding shaper is disabled.')
        assert_false(btn_add_shp.is_enabled())
        
        self.step.genStep('Swith to shaper %s and click check box "%s".' % (wan, el['checkbox enable_shaper']))
        shp_name.set(wan)
        time.sleep(15)
        ckb_en_shp.click(1)
        
        self.step.genStep('Verify err message "%s" is given, and the check box is still True.' % el['text err_disable_shaper'])
        assert_true(shaper.be.text(ui_name=el['text err_disable_shaper']).is_displayed())
        
        self.step.genStep('Switch to shaper %s and click check box "%s", verify the check box is False.' % (wan0, el['checkbox enable_shaper']))
        shp_name.set(wan0)
        ckb_en_shp.click(2)
        assert_false(ckb_en_shp.value)
        
        self.step.genStep('Appy and verify the shaper is disabled through checking rest url.')
        self.__apply()
        assert_false(getShaperByRestURL(direction='inbound')[wan0]['enable'])
        
        self.step.genStep('Switch to shaper %s and click check box "%s", verify the check box is False.' % (wan, el['checkbox enable_shaper']))
        shp_name.set(wan)
        ckb_en_shp.click(2)
        assert_false(ckb_en_shp.value)
        
        self.step.genStep('Click button cancel and verify the value of check boxes "%s" for all shaper are right through checking UI and rest url.' % el['checkbox enable_shaper'])
        self.btn_cancel.click(2)
        shp_name.set(wan0)
        assert_false(ckb_en_shp.value)
        shp_name.set(wan)
        assert_true(ckb_en_shp.value)
        rest_shp = getShaperByRestURL(direction='inbound')
        assert_true(rest_shp[rest_wan]['enable'])
        assert_false(rest_shp[wan0]['enable'])
        
        self.step.genStep('Click check box "%s" and apply, verify the value of check boxes "%s" for all shaper are right through checking UI and rest url.' % (el['checkbox enable_shaper'], el['checkbox enable_shaper']))
        ckb_en_shp.click(2)
        self.__apply()
        shp_name.set(wan0)
        assert_false(ckb_en_shp.value)
        shp_name.set(wan)
        assert_false(ckb_en_shp.value)
        rest_shp = getShaperByRestURL(direction='inbound')
        assert_false(rest_shp[rest_wan]['enable'])
        assert_false(rest_shp[wan0]['enable'])
        
        self.step.genStep('Swith to shaper %s and click check box "%s".' % (wan0, el['checkbox enable_shaper']))
        shp_name.set(wan0)
        ckb_en_shp.set(True)
        
        self.step.genStep('Verify err message "%s" is given, and the check box is still False.' % el['text err_enable_shaper'])
        assert_true(shaper.be.text(ui_name=el['text err_enable_shaper']).is_displayed())
        
        self.step.genStep('Switch to shaper %s and click check box "%s", verify the check box is True.' % (wan, el['checkbox enable_shaper']))
        shp_name.set(wan)
        ckb_en_shp.click(2)
        assert_true(ckb_en_shp.value)
        
        self.step.genStep('Appy and verify the shaper is enabled through checking rest url.')
        self.__apply()
        assert_true(getShaperByRestURL(direction='inbound')[rest_wan]['enable'])
        
        self.step.genStep('Switch to shaper %s and click check box "%s", verify the check box is True.' % (wan0, el['checkbox enable_shaper']))
        shp_name.set(wan0)
        ckb_en_shp.click(2)
        assert_true(ckb_en_shp.value)
        
        self.step.genStep('Click button cancel and verify the value of check boxes "%s" for all shaper are right through checking UI and rest url.' % el['checkbox enable_shaper'])
        self.btn_cancel.click(2)
        shp_name.set(wan)
        assert_true(ckb_en_shp.value)
        shp_name.set(wan0)
        assert_false(ckb_en_shp.value)
        rest_shp = getShaperByRestURL(direction='inbound')
        assert_true(rest_shp[rest_wan]['enable'])
        assert_false(rest_shp[wan0]['enable'])
        
        self.step.genStep('Click check box "%s" and apply, verify the value of the check boxes for all shaper are right through checking UI and rest url.' % el['checkbox enable_shaper'])
        ckb_en_shp.click(2)
        self.__apply()
        shp_name.set(wan)
        assert_true(ckb_en_shp.value)
        shp_name.set(wan0)
        assert_true(ckb_en_shp.value)
        rest_shp = getShaperByRestURL(direction='inbound')
        assert_true(rest_shp[rest_wan]['enable'])
        assert_true(rest_shp[wan0]['enable'])
        
        self.step.genStep('Switch to shaper %s and verify button "%s" is disabled.' % (wan, el['button def_del_shaper']))
        shp_name.set(wan)
        btn_del_shp = shaper.be.button(ui_name=el['button def_del_shaper'])
        assert_false(btn_del_shp.is_enabled())
        
        self.step.genStep('Delete shaper %s and verify the the shaper is deleted through checking web UI and REST URL.' % wan0)
        shp_name.set(wan0)
        btn_del_shp.click(2)
        del_shaper_sec = shaper.be.icon(attr=el['icon dialog_del_shp']).xpath
        shaper.be.button(ui_name=el['button delete'], section=del_shaper_sec).click(2)
        self.__apply()
        rest_shp = getShaperByRestURL(direction='inbound')
        assert_equal({}, rest_shp[wan0])
        assert_true({} != rest_shp[rest_wan])
        
        self.step.genStep('Click button "%s" and cancel, verify the shaper %s is not deleted through checking web UI and REST URL.' % (el['button def_del_shaper'], wan))
        btn_del_shp.click(2)
        shaper.be.button(ui_name=el['button delete'], section=del_shaper_sec).click(2)
        self.btn_cancel.click(2)
        rest_shp = getShaperByRestURL(direction='inbound')
        assert_equal({}, rest_shp[wan0])
        assert_true({} != rest_shp[rest_wan])
        assert_true(shaper.be.icon(attr=el['icon table_ctn'], section=sec_inbd).is_displayed())
        
        self.step.genStep('Delete shaper %s and verify the the shaper is deleted through checking web UI and REST URL.' % wan)
        btn_del_shp.click(2)
        shaper.be.button(ui_name=el['button delete'], section=del_shaper_sec).click(2)
        self.__apply()
        assert_true(shaper.be.text(ui_name=el['text no_shaper_inbound']).is_displayed())
        rest_shp = getShaperByRestURL(direction='inbound')
        assert_equal({}, rest_shp[rest_wan])
        assert_equal({}, rest_shp[wan0])
        
    def tearDown(self):
        try:
            Sel().createScreenShotOnFailure(time.ctime() + self.id())
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Delete all inbound shaper in cli.')
            self.__delInbdShaper()
            Sel().quit()

