import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.TestCurrentFlowsReclassifyFlows,
    pytest.mark.skip()
]
class TestCurrentFlowsReclassifyFlows(unittest.TestCase):
    """
    Verify the flow action Reclassify Flows works correctly.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.columns_checked = self.drive_data["columns_for_reclassify_check"]
        self.rp_remove = self.drive_data["route_policy_button"][0]
        self.rp_add = self.drive_data["route_policy_button"][1]
        self.rp_apply = self.drive_data["route_policy_button"][2]
        self.reclassify_time = int(self.drive_data["wait_time_for_reclassify"][0])
        
    def getRealDict(self, orig_entries):
        real_values = selColumns(orig_entries, self.columns_checked)
        real_dict = {}
        for item in real_values:
            real_dict[item[1]] = [item[0], item[2], item[3]]
        return real_dict
    
    def test_CurrentFlowsReclassifyFlows(self):
        self.step.genStep("Add three route policy, ICMP:gms_tunnel, tcp:gms_tunnel, udp:pass-through.")
        self.route = Route()
        add_rule = self.route.be.button(ui_name=self.route.ens['button add_rule'])
        add_rule.click()
        self.route.setEntry({'Priority':10, 'Protocol':'icmp'})
        add_rule.click()
        self.route.setEntry({'Priority':20, 'Protocol':'tcp'})
        add_rule.click()
        self.route.setEntry({'Priority':30, 'Protocol':'udp', self.route.be.el['vxoa_conf_route_policy']['table hdr_dest']:'[pass-through]'})
        self.route.be.button(ui_name=self.route.ens['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        self.route.saveChanges()
        
        self.step.genStep("Generate three flows: ICMP, TCP and UDP.")
        self.step.genInfo("Check if flows table is empty")
        currflows = CurrentFlows()
        assert_true(currflows.verifyCurrFlowsCount())
        udp_port = ['20002']
        tcp_port = ['20001']
        tgs_info = createAllTgInfos()
        self.tga = tgs_info[0]
        self.tgb = tgs_info[1]
        sendTrafficsOnPortsByIperf(self.tga, self.tgb, tcp_port)
        app_ip = getDeploymentByRestURL()['modeIfs'][0]['applianceIPs'][0]['ip']
        if app_ip == self.tga['app_ip']:
            client_tg = self.tga
            server_tg = self.tgb
        else:
            client_tg = self.tgb
            server_tg = self.tga
        sendTrafficsOnPortsByIperf(self.tga, self.tgb, udp_port, protocol='udp')
        pinging(self.tga, self.tgb)

        self.step.genStep("Add the 'Inbound Tunnel' to the table.")
        currflows.menu.select()
        currflows.opr.clickCustomize()
        currflows.opr.selectCustomizeOptions(['Inbound Tunnel'])
        currflows.opr.clickCustomizeOK()
        
        self.step.genStep("Get the current values of 'Status', 'Outbound Tunnel' and 'Inbound Tunnel' in flow table.")
        currflows.flt.apply()
        orig_entries = currflows.ftb.getEntry()
        real_dict = self.getRealDict(orig_entries)
        gms_tunnel = real_dict['tcp'][1]
        logging.info('The three values are: %s' % real_dict)
        
        self.step.genStep("Change all the route policies.")
        self.route.menu.select()
        row = self.route.getLineNum('10')
        self.route.table.clickGridCell([row, 0])
        self.route.setEntry({self.route.be.el['vxoa_conf_route_policy']['table hdr_dest']:'[pass-through]'})
        row = self.route.getLineNum('20')
        self.route.table.clickGridCell([row, 0])
        self.route.setEntry({self.route.be.el['vxoa_conf_route_policy']['table hdr_dest']:'[pass-through]'})
        row = self.route.getLineNum('30')
        self.route.table.clickGridCell([row, 0])
        self.route.setEntry({self.route.be.el['vxoa_conf_route_policy']['table hdr_dest']:'[auto optimized]'})
        self.route.be.button(ui_name=self.route.ens['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        self.route.saveChanges()
        
        self.step.genStep("Check all the values of 'status', 'Outbound Tunnel' and 'Inbound Tunnel' are right.")
        real_dict['tcp'][0] = real_dict['udp'][0] = real_dict['icmp'][0] = 'ALERT'
        expect_dict = real_dict
        logging.info('The value expected are %s' % expect_dict)
        currflows.menu.select()
        currflows.flt.apply()
        orig_entries = currflows.ftb.getEntry()
        real_dict = self.getRealDict(orig_entries)
        logging.info('The real values are %s' % real_dict)
        assert_true(real_dict == expect_dict)
        
        self.step.genStep("Check the function of 'Reclassify Selected' is good.")        
        self.step.genInfo("Get the line index of icmp entry.")
        orig_entries = currflows.ftb.getEntry()
        protocol_list = selColumns(orig_entries, [self.columns_checked[1]])
        icmp_index = protocol_list.index(['icmp'])
        currflows.ftb.selectEntry([icmp_index])
        currflows.opr.selectReclassifyFlows('Reclassify Selected')
        Sel().alert("ok")
        time.sleep(self.reclassify_time)
        currflows.flt.apply()
        orig_entries = currflows.ftb.getEntry()
        real_dict = self.getRealDict(orig_entries)
        expect_dict['icmp'][1] = 'pass-through'
        logging.info("The real values are %s" % real_dict)
        logging.info("The values expected are %s" % expect_dict)
        assert_true(real_dict == expect_dict)
        
        self.step.genStep("Check the function of 'Reclassify All Returned' is good.")
        currflows.flt.protocol('tcp')
        currflows.flt.apply()
        currflows.opr.selectReclassifyFlows('Reclassify All Returned')
        Sel().alert("ok")
        time.sleep(self.reclassify_time)
        currflows.flt.protocol('ip')
        currflows.flt.apply()
        orig_entries = currflows.ftb.getEntry()
        real_dict = self.getRealDict(orig_entries)
        expect_dict['tcp'][1] = 'pass-through'
        logging.info("The real values are %s" % real_dict)
        logging.info("The values expected are %s" % expect_dict)
        assert_true(real_dict == expect_dict)

        self.step.genStep("Check the function of 'Reclassify All' is good.")
        currflows.opr.selectReclassifyFlows('Reclassify All')
        Sel().alert("ok")
        time.sleep(self.reclassify_time)
        currflows.flt.apply()
        orig_entries = currflows.ftb.getEntry()
        real_dict = self.getRealDict(orig_entries)
        expect_dict['udp'] = ['OPTIMIZED', gms_tunnel, 'None']
        logging.info("The real values are %s" % real_dict)
        logging.info("The values expected are %s" % expect_dict)
        assert_true(real_dict == expect_dict)
        
    def tearDown(self):
        try:
            self.step.genStep("Remove all the route policy.")
            self.route.menu.select()
            self.route.delAllRules()
            self.route.be.button(ui_name=self.route.ens['button apply']).click()
            self.route.waitWaitingDialogInvisiable()
            self.route.saveChanges()
            Logout().logout()
            self.step.genStep("Stop all the flows and close the ssh session.")
            pingAbort(self.tga)
            abortSendTrafficsByIperf(self.tga, self.tgb)
            clearAllTgInfos([self.tga, self.tgb])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
