import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.TestCurrentFlowsDetailDialogContent,
    pytest.mark.skip()
]
class TestCurrentFlowsDetailDialogContent(unittest.TestCase):
    """
    Verify the content of Detail dialog.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_currentFlowsDetailDialogContent(self):
        cf = CurrentFlows()
        self.step.genStep('Verify table is empty.')
        assert_true(cf.verifyCurrFlowsCount())
        self.step.genStep("Start ICMP traffic")
        self.tgs_icmp = createAllTgInfos()
        pinging(self.tgs_icmp[0], self.tgs_icmp[1])
        self.step.genStep("Get data from flow table")
        assert_true(cf.verifyCurrFlowsCount(3,5,1))
        self.step.genStep('Wait for seconds.')
        time.sleep(15)
        self.step.genStep("Click detail link")
        rows = cf.data(exclude_orch=False, exclude_portal=False)
        row = [x for x in rows if 'Icmp' in x][0]
        index = rows.index(row) + 1
        cf.tb.select(row=index, column=cf.el['table def_detail'], click=2)
        
        self.step.genStep("Get flow details from UI.")
        ui_general = cf.getFlowDetail(cf.el['link tab_general'])
        ui_tcpstats = cf.getFlowDetail(cf.el['link tab_tcpstats'])
        ui_nat = cf.getFlowDetail(cf.el['link tab_natdetails'])
        self.step.genStep("Close Flow Detail Dialog")
        cf.be.button(ui_name=cf.el['button close'], section=cf.be.icon(attr=cf.el['icon detail_btn']).xpath).click(2)
        
        self.step.genStep("Get flow details from Rest URL.")
        rest_data = cf.getFlowDetailRest('Icmp')
        rs_general = rest_data[cf.el['link tab_general']]
        rs_tcpstats = rest_data[cf.el['link tab_tcpstats']]
        rs_nat = rest_data[cf.el['link tab_natdetails']]
        
        self.step.genStep("Verify flow details are consistent between UI and Rest URL.")
        self.step.genInfo("Verify %s tab." % cf.el['link tab_general'])
        for key in list(rs_general.keys()):
            if key == cf.el['text stats']:
                for item in list(rs_general[key].keys()):
                    self.step.genInfo('UI: %s, Rest: %s.' % (ui_general[key][item], rs_general[key][item]))
                    if item == cf.el['text up_time']:
                        regrex = r'\d+\.?\d*'
                        ui_time = re.findall(regrex, ui_general[key][item])
                        rs_time = re.findall(regrex, rs_general[key][item])
                        assert_true(float(ui_time[0]*60+ui_time[1] if len(ui_time)>1 else ui_time[0]) < float(rs_time[0]*60+rs_time[1] if len(rs_time)>1 else rs_time[0]))
                    elif item in [cf.el['text for_reset'], cf.el['text active'], cf.el['text src_ip'], cf.el['text dst_ip']]:
                        assert_equal(ui_general[key][item], rs_general[key][item])
                    elif 'Ratio' in item:
                        pass
                    else:
                        ui_general[key][item] = ui_general[key][item].replace(',', '')
                        assert_true(float(ui_general[key][item]) <= float(rs_general[key][item]))
            else:
                self.step.genInfo('UI: %s, Rest: %s.' % (ui_general[key], rs_general[key]))
                assert_equal(ui_general[key], rs_general[key])
        self.step.genInfo("Verify %s tab." % cf.el['link tab_tcpstats'])
        ui_tcpstats['TCP-Stats']['TCP timer info:'] = re.sub(r'now.*?\] ','', ui_tcpstats['TCP-Stats']['TCP timer info:'])
        rs_tcpstats['TCP-Stats']['TCP timer info:'] = re.sub(r'now.*?\] ','', rs_tcpstats['TCP-Stats']['TCP timer info:'])
        self.step.genInfo('UI: %s, Rest: %s.' % (ui_tcpstats, rs_tcpstats))
        assert_equal(ui_tcpstats, rs_tcpstats)
        self.step.genInfo("Verify %s tab." % cf.el['link tab_natdetails'])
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
