import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.TestFlowsDetailDialogContent
]
class TestFlowsDetailDialogContent(unittest.TestCase):
    """
    Verify the content of detail dialog.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.flows = FlowsTab()
        menu = Menu()
        menu.open(self.flows.menu_nav[0], self.flows.menu_nav[1])
        app = ApMgmGlobals.getAppliance()
        DynaTree().select("%s (%s)" % (app['mgmt_addr'], app['name'].upper()))
        
    def test_FlowsDetailDialogContent(self):
        self.step.genStep('Verify no flow is displayed.')
        assert_true(self.flows.verifyCurrFlowsCount())
        self.step.genStep("Start ICMP traffic")
        self.tgs_icmp = createAllTgInfos()
        pinging(self.tgs_icmp[0], self.tgs_icmp[1])
        self.step.genStep('Wait for seconds.')
        time.sleep(15)
        self.step.genStep("Get data from flow table")
        assert_true(self.flows.verifyCurrFlowsCount(expected=1))
        self.step.genStep("Click detail link")
        rows = self.flows.data(exclude_orch=False, exclude_portal=False)
        row = [x for x in rows if 'icmp' in x][0]
        index = rows.index(row) + 1
        self.flows.tb.select(row=index, column=self.flows.el['table detail'])
        
        self.step.genStep("Get flow details from UI.")
        ui_general = self.flows.getFlowDetail(self.flows.el['link tab_general'])
        ui_tcpstats = self.flows.getFlowDetail(self.flows.el['link tab_tcpstats'])
        ui_nat = self.flows.getFlowDetail(self.flows.el['link tab_natdetails'])
        
        self.step.genStep("Close Flow Detail Dialog")
        self.flows.be.button(ui_name=self.flows.el['button close'], section=self.flows.be.icon(attr=self.flows.el['icon detail_btn']).xpath).click(2)
        
        self.step.genStep("Get flow details from Rest URL.")
        rest_data = self.flows.getFlowDetailRest(0)
        rs_general = rest_data[self.flows.el['link tab_general']]
        rs_tcpstats = rest_data[self.flows.el['link tab_tcpstats']]
        rs_nat = rest_data[self.flows.el['link tab_natdetails']]
        
        self.step.genStep("Verify flow details are consistent between UI and Rest URL.")
        self.step.genInfo("Verify %s tab." % self.flows.el['link tab_general'])
        for key in list(rs_general.keys()):
            if key == self.flows.el['text stats']:
                for item in list(rs_general[key].keys()):
                    self.step.genInfo('UI: %s, Rest: %s.' % (ui_general[key][item], rs_general[key][item]))
                    if item == self.flows.el['text up_time']:
                        regrex = r'\d+\.?\d*'
                        ui_time = re.findall(regrex, ui_general[key][item])
                        rs_time = re.findall(regrex, rs_general[key][item])
                        assert_true(float(ui_time[0]*60+ui_time[1] if len(ui_time)>1 else ui_time[0]) < float(rs_time[0]*60+rs_time[1] if len(rs_time)>1 else rs_time[0]))
                    elif item in [self.flows.el['text for_reset'], self.flows.el['text is_active'], self.flows.el['text src_ip'], self.flows.el['text dst_ip']]:
                        assert_equal(ui_general[key][item], rs_general[key][item])
                    elif 'Ratio' in item:
                        pass
                    else:
                        assert_true(float(ui_general[key][item].replace(',','')) <= float(rs_general[key][item]))
            else:
                self.step.genInfo('UI: %s, Rest: %s.' % (ui_general[key], rs_general[key]))
                assert_equal(ui_general[key], rs_general[key])
        self.step.genInfo("Verify %s tab." % self.flows.el['link tab_tcpstats'])
        self.step.genInfo('UI: %s, Rest: %s.' % (ui_tcpstats, rs_tcpstats))
        ui_tcpstats['TCP-Stats']['TCP timer info:'] = re.sub(r'now.*?\] ','', ui_tcpstats['TCP-Stats']['TCP timer info:'])
        rs_tcpstats['TCP-Stats']['TCP timer info:'] = re.sub(r'now.*?\] ','', rs_tcpstats['TCP-Stats']['TCP timer info:'])
        assert_equal(ui_tcpstats, rs_tcpstats)
        self.step.genInfo("Verify %s tab." % self.flows.el['link tab_natdetails'])
        self.step.genInfo('UI: %s, Rest: %s.' % (ui_nat, rs_nat))
        assert_equal(ui_nat, rs_nat)
        
    def tearDown(self):
        try:
            self.step.genStep("Stop ICMP traffic")
            pingAbort(self.tgs_icmp[0])
            clearAllTgInfos(self.tgs_icmp)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
