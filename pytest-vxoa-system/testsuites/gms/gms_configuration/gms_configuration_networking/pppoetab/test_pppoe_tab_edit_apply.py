import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.pppoetab,
    pytest.mark.test_pppoetab_edit_apply
]
class TestPppoeTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Pppoe Tab works well.
    author: llei
    """

    def init(self):
        self.report = Pppoetab()
        self.report.vel = self.report.be.el['vxoa_conf_pppoe']
        self.conf_settings = []

        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'router'))
        spsession.close()

    def before(self):
        self.columns = list(self.report.be.dict_filter(self.report.el, ['table edit', 'table details']).values())

    def extra(self):
        self.edit_sec = self.report.be.icon(attr=self.report.vel['icon pppoe_dlg'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()

    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add']).click(2)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox a_p_user_name'], section="%s - %s" % (self.report.vel['text a_p_add_pppoe'], self.app['name'].upper()), axes='following-sibling').set(genRandomChar('alphabet', 8))
        self.report.be.inputbox(ui_name=self.report.vel['inputbox a_p_password'], section="%s - %s" % (self.report.vel['text a_p_add_pppoe'], self.app['name'].upper()), axes='following-sibling').set(genRandomChar('alphabet', 8))
        self.report.be.button(ui_name=self.report.vel['button a_p_add'], section=self.report.be.icon(attr=self.report.vel['icon pppoe_ctn']).loc.find_element_by_xpath("../..")).click(1)

        self.conf_settings.append(self.app_name)
        self.conf_settings.extend(self.report.vtb.data([self.report.el['table pppoe_name'], self.report.el['table ethernet_device']], True)[0])

    def restore(self):
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'bridge'))
        spsession.close()

    def test_PppoeTabEditApply(self):
        self.gmsEditApplyTemp()
