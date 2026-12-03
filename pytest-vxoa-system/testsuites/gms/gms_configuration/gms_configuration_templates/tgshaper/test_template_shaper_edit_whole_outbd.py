import pytest
from api.common.gms_dependency import *
from api.common.table import Table

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgshaper,
    pytest.mark.test_tgShaperAddDelDisEnableOutbd
]
class TestTgShaperAddDelDisEnableOutbd(unittest.TestCase):
    """
    sel-889:Verify shaper for outbound can be deleted, added, enabled and disabled.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.tg.tb = Table('')
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_tgShaperAddDelDisEnableOutbd(self):
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        el = self.tg.be.el['gms_templates_shaper']
        
        self.temp = self.tg.el['link tn_shaper']
        self.step.genStep("Switch to '%s'." % self.temp)
        self.tg.switchTemplate(self.temp)
        
        wan = el['text interface_default']
        wan0 = el['text interface_name0']
        sec_btn_ctn = self.tg.be.icon(attr=self.tg.be.el['gms_templates']['icon tmp_btn_grp']).xpath
        btn_save = self.tg.be.button(ui_name=self.tg.be.el['gms_templates']['button save'], section=sec_btn_ctn)
        btn_cancel = self.tg.be.button(ui_name=self.tg.be.el['gms_templates']['button cancel'], section=sec_btn_ctn)
        sec_outbd = self.tg.be.icon(attr=el['icon cmn_block'], num=2).xpath
        shp_name = self.tg.be.select(ui_name=el['select shaper_name'], section=sec_outbd)
        
        self.step.genStep('Verify shaper "%s" is enabled can not be disabled.' % wan)
        ckb_en_shp = self.tg.be.checkbox(ui_name=el['checkbox enable_shaper'], section=sec_outbd, axes='preceding-sibling')
        assert_true(ckb_en_shp.value)
        assert_false(ckb_en_shp.is_enabled())
        
        self.step.genStep('Verify default shaper "%s" can not be deleted.' % wan)
        btn_del_shp = self.tg.be.button(ui_name=el['button def_del_shaper'], section=sec_outbd)
        assert_false(btn_del_shp.is_enabled())
        
        self.step.genStep('Add a new shaper %s then cancel it.' % wan0)
        btn_add_shp = self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_outbd)
        btn_add_shp.click(0.5)
        crt_shaper_sec = self.tg.be.icon(attr=el['icon dialog_crt_shp_out']).xpath
        self.tg.be.inputbox(ui_name=el['inputbox shaper_name'], section=crt_shaper_sec).set(wan0+'\ue004')
        self.tg.be.button(ui_name=el['button add'], section=el['text add_shaper']).click(0.5)
        btn_cancel.click(5)
        
        self.step.genStep('Verify shaper "%s" is still exist  and shaper "%s" is canceld.' % (wan, wan0))
        assert_equal([wan], self.tg.be.select(ui_name=el['select shaper_name'], section=sec_outbd).options)
        
        self.step.genStep('Add new shaper "%s".' % wan0)
        self.tg.switchTemplate(self.temp)
        btn_add_shp = self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_outbd)
        btn_add_shp.click(0.5)
        self.tg.be.inputbox(ui_name=el['inputbox shaper_name'], section=crt_shaper_sec).set(wan0+'\ue004')
        self.tg.be.button(ui_name=el['button add'], section=el['text add_shaper']).click(0.5)
        btn_save.click(0.5)
        self.tg.waitWaitingDialogInvisiable()
        time.sleep(5)
        
        self.step.genStep('Verify they can be added successful through checking web UI.')
        shp_name = self.tg.be.select(ui_name=el['select shaper_name'], section=sec_outbd)
        assert_equal([wan, wan0], shp_name.options)
        assert_equal(wan0, shp_name.value)
        
        self.step.genStep('Verify the new shaper is disabled by default.')
        ckb_en_shp = self.tg.be.checkbox(ui_name=el['checkbox enable_shaper'], section=sec_outbd, axes='preceding-sibling')
        assert_false(ckb_en_shp.value)
        
        self.step.genStep('Verify button for adding shaper is enabled.')
        btn_add_shp = self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_outbd)
        assert_true(btn_add_shp.is_enabled())
        
        self.step.genStep('Switch to shaper %s and click check box "%s", verify the check box is True.' % (wan0, el['checkbox enable_shaper']))
        shp_name.set(wan0)
        ckb_en_shp.click(0.3)
        assert_true(ckb_en_shp.value)
        
        self.step.genStep('Click button cancel and verify the value of check boxes "%s" for all shaper are right through checking UI.' % el['checkbox enable_shaper'])
        btn_cancel.click(5)
        shp_name = self.tg.be.select(ui_name=el['select shaper_name'], section=sec_outbd)
        shp_name.set(wan)
        ckb_en_shp = self.tg.be.checkbox(ui_name=el['checkbox enable_shaper'], section=sec_outbd, axes='preceding-sibling')
        assert_true(ckb_en_shp.value)
        shp_name.set(wan0)
        assert_false(ckb_en_shp.value)
        assert_equal([wan, wan0], shp_name.options)
        
        self.step.genStep('Click check box "%s" and apply, verify the value of check boxes "%s" for all shaper are right through checking UI.' % (el['checkbox enable_shaper'], el['checkbox enable_shaper']))
        ckb_en_shp.click(0.3)
        btn_save.click(0.5)
        self.tg.waitWaitingDialogInvisiable()
        time.sleep(5)
        shp_name = self.tg.be.select(ui_name=el['select shaper_name'], section=sec_outbd)
        shp_name.set(wan0)
        ckb_en_shp = self.tg.be.checkbox(ui_name=el['checkbox enable_shaper'], section=sec_outbd, axes='preceding-sibling')
        assert_true(ckb_en_shp.value)
        shp_name.set(wan)
        assert_true(ckb_en_shp.value)
        
        self.step.genStep('Delete shaper %s and cancel, verify all the setting is canceled through checking web UI.' % wan0)
        shp_name.set(wan0)
        btn_del_shp = self.tg.be.button(ui_name=el['button def_del_shaper'], section=sec_outbd)
        btn_del_shp.click(0.5)
        del_shaper_sec = self.tg.be.icon(attr=el['icon dialog_del_shp_out']).xpath
        self.tg.be.button(ui_name=el['button del'], section=el['text delete_shaper']).click(0.5)
        btn_cancel.click(5)
        shp_name = self.tg.be.select(ui_name=el['select shaper_name'], section=sec_outbd)
        shp_name.set(wan0)
        ckb_en_shp = self.tg.be.checkbox(ui_name=el['checkbox enable_shaper'], section=sec_outbd, axes='preceding-sibling')
        assert_true(ckb_en_shp.value)
        shp_name.set(wan)
        assert_true(ckb_en_shp.value)
        
        self.step.genStep('Delete shaper %s and apply, verify the shaper is deleted through checking web UI.' % wan0)
        shp_name.set(wan0)
        btn_del_shp = self.tg.be.button(ui_name=el['button def_del_shaper'], section=sec_outbd)
        btn_del_shp.click(0.5)
        self.tg.be.button(ui_name=el['button del'], section=el['text delete_shaper']).click(0.5)
        btn_save.click()
        self.tg.waitWaitingDialogInvisiable()
        time.sleep(5)
        shp_name = self.tg.be.select(ui_name=el['select shaper_name'], section=sec_outbd)
        assert_equal([wan], shp_name.options)
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            time.sleep(10)
            self.tg.deselectAllTemplates()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
