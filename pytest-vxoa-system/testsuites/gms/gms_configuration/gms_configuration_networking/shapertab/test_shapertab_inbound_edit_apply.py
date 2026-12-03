import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_inbound_edit_apply
]
class TestShaperTabInboundEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Shaper - Inbound Tab works well.
    author: llei
    """
    def init(self):
        self.report = ShaperTab(False)
        self.report.vel = self.report.be.el['vxoa_conf_shaper']

    def before(self):
        self.step.genStep('Click button "%s" to switch to inbound mode.' % self.report.el['button inbound'])
        sec_shp_ctn = self.report.be.icon(attr=self.report.el['icon shaper_mode']).xpath
        self.report.be.button(ui_name=self.report.el['button inbound'], section=sec_shp_ctn).click(1)

    def config(self):
        self.ob_sec1 = self.report.be.icon(attr=self.report.vel['icon ib_btns']).loc
        self.ob_sec2 = self.report.be.icon(attr=self.report.vel['icon shaper_ctn']).loc
        self.add_shaper = self.report.be.button(ui_name=self.report.vel['button def_add_shaper'], section=self.ob_sec1)
        self.del_shaper = self.report.be.button(ui_name=self.report.vel['button def_del_shaper'], section=self.ob_sec1)
        self.shaper_name = self.report.be.select(ui_name=self.report.vel['select shaper_name'], section=self.ob_sec1)

        self.add_shaper.click()
        self.report.vtb = self.report.tb(table=self.ob_sec2)
        traffic_name = genRandomChar('alphabet', 8)
        priority = random.randint(1,10)
        min_bandwidth = random.randint(1,100)
        excess_weighting = random.randint(1, 100)
        max_bandwidth = random.randint(1, 100)
        max_wait_time = random.randint(1, 100)
        rate_limit = random.randint(1, 100)
        self.report.vtb.set(row=1, value=[None, traffic_name, priority, min_bandwidth, None, excess_weighting, max_bandwidth, None, max_wait_time, rate_limit])

        self.conf_settings = [self.app_name, 'wan', '4000', '1', traffic_name, str(priority), str(min_bandwidth), str(excess_weighting), str(max_bandwidth), str(max_wait_time), str(rate_limit), 'Yes']
        self.step.genStep('self.conf_settings ====== "%s"' % self.conf_settings)

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.report.be.button(ui_name=self.report.vel['button def_del_shaper']).click(1)
        del_shaper_sec = self.report.be.icon(attr=self.report.vel['icon dialog_del_shp']).xpath
        self.report.be.button(ui_name=self.report.vel['button delete'], section=del_shaper_sec).click(0.5)
        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_ShaperTabInboundEditApply(self):
        self.gmsEditApplyTemp()
