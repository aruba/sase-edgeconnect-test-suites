import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_reset_flows
]

class TestFlowsResetFlows(unittest.TestCase):
    """
    Verify the flow action Reset Flows works correctly
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        menu = Menu()
        tabnav = TabNav()
        self.flowstab = FlowsTab()
        menu.open(self.flowstab.menu_nav[0], self.flowstab.menu_nav[1])
        self.tree = DynaTree()
        self.tree.select(self.tree.el['link tree_root'])
        
        self.ports = self.drive_data["reset_ports"]
        self.num_flows = len(self.ports)
        self.maxflow = random.randint(1, 13)
        self.defmaxflow = self.drive_data['default_maxflows'][0]
        self.udp_port = ['42']
        
    def __resetFlows(self, option):
        self.flowstab.be.link(ui_name=self.flowstab.el['link reset_flows']).click(1)
        self.flowstab.be.link(ui_name=option).click()
        msg_bar = self.flowstab.be.icon(attr=self.flowstab.be.el['common_element']['icon global_msg']).xpath
        self.flowstab.be.wait(30).until(self.flowstab.be.ec.text_to_be_present_in_element(msg_bar, self.flowstab.el['text msg_reset_suc']))
        
    def test_FlowsResetFlows(self):
        self.step.genStep("Verify flows table is empty")
        assert_true(self.flowstab.verifyCurrFlowsCount(interval=60))
        self.step.genStep("Generate %d TCP flows" % self.num_flows)
        self.tgnfos = createAllTgInfos()
        sendTrafficsOnPortsByIperf(self.tgnfos[0], self.tgnfos[1], self.ports)
        self.step.genStep("Verify %d TCP entries are shown(2 appliances)" % (self.num_flows * 2))
        assert_true(self.flowstab.verifyCurrFlowsCount(expected=self.num_flows * 2))
        flows_all = self.flowstab.data(columns=[self.flowstab.el['table ip1'],self.flowstab.el['table ip2'],self.flowstab.el['table port2']])
        self.step.genInfo("All flows: %s" % flows_all)

        self.step.genStep("Verify 'Reset Selected'")
        self.tree.disselect(self.tree.el['link tree_root'])
        self.tree.select(self.tree.getAppliances()[0])
        self.flowstab.tb(index=self.flowstab.el['table port2'])
        flows_selected = random.sample(self.flowstab.data(columns=[self.flowstab.el['table ip1'],self.flowstab.el['table ip2'],self.flowstab.el['table port2']]), 3)
        rows_selected = [x[2] for x in flows_selected]
        self.flowstab.tb.select(row=rows_selected, column=self.flowstab.el['table port2'])
        self.step.genInfo("Selected flows: %s" % flows_selected)
        self.__resetFlows("Reset Selected")
        exp_count = len(flows_all) - len(flows_selected) * 2 
        self.tree.select(self.tree.el['link tree_root'])
        time.sleep(4)
        assert_true(self.flowstab.verifyCurrFlowsCount(expected=exp_count))
        curr_flows = self.flowstab.data(columns=[self.flowstab.el['table ip1'],self.flowstab.el['table ip2'],self.flowstab.el['table port2']])
        self.step.genInfo("Verify the selected flows are removed from the table")
        self.step.genInfo("Remain flows: %s" % curr_flows)
        assert_true(assertDeleted(flows_all, curr_flows, (flows_selected * 2)))
        
        self.step.genStep("Verify 'Reset All Returned'")
        orig_flows = curr_flows
        self.flowstab.be.inputbox(ui_name=self.flowstab.el['inputbox def_max_flows']).set(self.maxflow)
        self.flowstab.apply()
        flows_returned = self.flowstab.data(columns=[self.flowstab.el['table ip1'],self.flowstab.el['table ip2'],self.flowstab.el['table port2']])
        flows_returned = list(list(x) for x in (set(tuple(x) for x in flows_returned)))
        self.step.genInfo("Returned flows: %s" % flows_returned)
        self.__resetFlows("Reset All Returned")
        exp_count = exp_count - len(flows_returned) * 2
        self.flowstab.be.inputbox(ui_name=self.flowstab.el['inputbox def_max_flows']).set(self.defmaxflow)
        time.sleep(4)
        assert_true(self.flowstab.verifyCurrFlowsCount(expected=exp_count))
        curr_flows = self.flowstab.data(columns=[self.flowstab.el['table ip1'],self.flowstab.el['table ip2'],self.flowstab.el['table port2']])
        self.step.genInfo("Verify the returned flows are removed from the table")
        assert_true(assertDeleted(orig_flows, curr_flows, (flows_returned * 2)))
        self.step.genInfo("Remain flows: %s" % list(list(x) for x in (set(tuple(x) for x in curr_flows))))
        
        self.step.genStep("Verify 'Reset All'")
        self.__resetFlows("Reset All")
        self.step.genInfo("Verify all flows are removed from the table")
        time.sleep(4)
        assert_true(self.flowstab.verifyCurrFlowsCount())
        
        self.step.genStep("Verify ICMP and UDP flows")
        pinging(self.tgnfos[0], self.tgnfos[1])
        sendTrafficsOnPortsByIperf(self.tgnfos[0], self.tgnfos[1], self.udp_port, protocol='udp')
        assert_true(self.flowstab.verifyCurrFlowsCount(expected=4))
        self.flowstab.setCustomize({self.flowstab.el['checkbox customize_out_tx_bytes']:True,
                                    self.flowstab.el['checkbox customize_inb_rx_bytes']:True,
                                    self.flowstab.el['checkbox customize_hostname']:True,
                                    self.flowstab.el['checkbox customize_starttime']:True})
        time.sleep(60)
        self.flowstab.apply()
        flows_before = self.flowstab.data(columns=[self.flowstab.el['checkbox customize_hostname'], self.flowstab.el['table port2'], self.flowstab.el['checkbox customize_starttime'], self.flowstab.el['checkbox customize_out_tx_bytes'], self.flowstab.el['checkbox customize_inb_rx_bytes']])
        self.step.genInfo("before: %s" % flows_before)
        self.step.genStep("Reset all flows")
        self.__resetFlows("Reset All Returned")
        self.step.genStep("Verify Bytes and Uptime are reset")
        time.sleep(5)
        self.flowstab.apply()
        time.sleep(5)
        flows_after = self.flowstab.data(columns=[self.flowstab.el['checkbox customize_hostname'], self.flowstab.el['table port2'], self.flowstab.el['checkbox customize_starttime'], self.flowstab.el['checkbox customize_out_tx_bytes'], self.flowstab.el['checkbox customize_inb_rx_bytes']])
        self.step.genInfo("after: %s" % flows_after)
        for num, item_before in enumerate(flows_before):
            self.step.genInfo("Flow #%s:" % (num+1))
            for item_after in flows_after:
                if item_before[0:2] == item_after[0:2]:
                    for i in range(2,5):
                        assert_true(item_before[i] != '')
                        if i == 2:
                            a = time.strptime(item_before[i], '%H:%M:%S')
                            b = time.strptime(item_after[i], '%H:%M:%S')
                            self.step.genInfo("before: %s, after: %s" % (a, b))
                            assert_true(b > a)
                        else:
                            a = int(''.join(re.findall(r'\d+', item_before[i])))
                            b = int(''.join(re.findall(r'\d+', item_after[i])))
                            self.step.genInfo("before: %s, after: %s" % (a, b))
                            assert_true(a >= b)
        
        self.step.genStep("Re-establish %d TCP flows" % self.num_flows)
        orig_flows = self.flowstab.data(columns=[self.flowstab.el['table ip1'],self.flowstab.el['table ip2'],self.flowstab.el['table port2']])
        sendTrafficsOnPortsByIperf(self.tgnfos[0], self.tgnfos[1], self.ports)
        self.step.genStep("Verify %d TCP entries are shown again" % (self.num_flows*2))
        assert_true(self.flowstab.verifyCurrFlowsCount(expected=(self.num_flows+2)*2))
        curr_flows = self.flowstab.data(columns=[self.flowstab.el['table ip1'],self.flowstab.el['table ip2'],self.flowstab.el['table port2']])
        self.step.genInfo("orig_flows, curr_flows, flows_all : %s. %s. %s" % (orig_flows, curr_flows, flows_all))
        assert_true(assertInserted(orig_flows, curr_flows, flows_all))
        
    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            abortSendTrafficsByIperf(self.tgnfos[0], self.tgnfos[1])
            pingAbort(self.tgnfos[0])
            clearAllTgInfos(self.tgnfos)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
