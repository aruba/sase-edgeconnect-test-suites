import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_outbound_edit_apply
]
class TestShaperTabOutboundEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Shaper - Outbound Tab works well.
    author: llei
    """
    def init(self):
        self.report = ShaperTab()
        self.report.vel = self.report.be.el['vxoa_conf_shaper']

    def config(self):
        self.ob_sec1 = self.report.be.icon(attr=self.report.vel['icon ob_btns'], attr_partial=False).loc
        self.ob_sec3 = self.report.be.icon(attr=self.report.vel['icon margin_ctn'], attr_partial=False, ignore_hidden=True).loc.find_element_by_xpath("..")
        self.ob_sec4 = self.report.be.icon(attr=self.report.vel['icon pt_max']).loc.find_element_by_xpath("..")
        self.add_shaper = self.report.be.button(ui_name=self.report.vel['button def_add_shaper'], section=self.ob_sec1)
        self.del_shaper = self.report.be.button(ui_name=self.report.vel['button def_del_shaper'], section=self.ob_sec1)
        self.shaper_name = self.report.be.select(ui_name=self.report.vel['select shaper_name'], section=self.ob_sec1)
        self.max_bw = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_wan_max_bw'], section=self.ob_sec3)
        self.pt_bw = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_max_bw'], section=self.ob_sec4)
        self.report.vtb = self.report.tb(table=self.ob_sec3)

        self.add_shaper.click()
        create_sec = self.report.be.icon(attr=self.report.vel['icon dialog_crt_shp_out']).xpath
        selector = self.report.be.select(section=create_sec)
        selector.set(random.choice(selector.options))
        self.report.be.button(ui_name=self.report.vel['button add'], section=create_sec).click()
        traffic_name = genRandomChar('alphabet', 8)
        priority = random.randint(1,10)
        min_bandwidth = random.randint(1,100)
        excess_weighting = random.randint(1, 100)
        max_bandwidth = random.randint(1, 100)
        max_wait_time = random.randint(1, 100)
        rate_limit = random.randint(1, 100)
        max_wan_bandwidth = random.randint(1, 4000)
        self.report.vtb.set(row=1, value=[None, traffic_name, priority, min_bandwidth, None, excess_weighting, max_bandwidth, None, max_wait_time, rate_limit])
        self.max_bw.set(max_wan_bandwidth)
        self.pt_bw.set(random.randint(1, 4000))
        self.conf_settings = [self.app_name, 'wan0', str(max_wan_bandwidth), '1', traffic_name, str(priority), str(min_bandwidth), str(excess_weighting), str(max_bandwidth), str(max_wait_time), str(rate_limit), 'Yes']

    def test_ShaperTabOutboundEditApply(self):
        self.gmsEditApplyTemp()

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Delete all outbound shaper in cli.')
            spsession = session.Appliance(self.app)
            cmd_wan0 = 'no shaper outbound %s' % self.report.vel['text interface_wan0']
            spsession.execute(cmd_wan0)
            spsession.execute('write memory')
            spsession.close()
            Sel().quit()
