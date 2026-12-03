import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.bgptab,
    pytest.mark.test_bgptab_peers_edit_apply
]
class TestBgbTabPeersEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in BGP Peers tab works well.
    author: llei
    """

    def init(self):
        self.report = BgpTab('Peers')
        self.report.vel = self.report.be.el['vxoa_conf_bgp']
        self.conf_settings = []

    def before(self):
        self.step.genStep('Click on button "%s" to change to report "%s".' % (self.report.el['button def_peers'], self.report.el['text title']))
        self.report.be.button(ui_name=self.report.el['button def_peers']).click()

    def extra(self):
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.columns = list(self.report.be.dict_filter(self.report.vel, ['table edit', 'table peer_state', 'table establish', 'table peer_details']).values())

    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add']).click()
        self.report.be.inputbox(ui_name=self.report.vel['inputbox p_ip'], section=self.report.vel['section p_add'],axes='following-sibling').set(genIpAddr()[0])
        self.report.be.inputbox(ui_name=self.report.vel['inputbox p_asn'], section=self.report.vel['section p_add'],axes='following-sibling').set(random.randint(0, 65535))
        self.report.be.button(ui_name=self.report.vel['button p_add'], section=self.report.vel['section p_add']).click(1)

        self.conf_settings.append(self.app_name)
        self.conf_settings.extend(self.report.vtb.data([self.report.vel['table edit'], self.report.vel['table pass']], False)[0][:-1])

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button def_apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_BgbTabPeersEditApply(self):
        self.gmsEditApplyTemp()