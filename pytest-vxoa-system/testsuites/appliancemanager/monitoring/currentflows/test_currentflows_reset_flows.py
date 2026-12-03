import pytest
from api.common.apmgm_dependency import *
import re
import time

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.currentflowsTC_11,
    pytest.mark.skip()
]

class TestCurrentFlowsResetFlows(unittest.TestCase):
    """
    Verify the flow action Reset Flows works correctly
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.currflows = CurrentFlows()
        self.ports = self.drive_data["ports"]
        self.num_flows = len(self.ports)
        self.colN2C = self.drive_data['flow_table_reset_columns']
        self.selrow = self.drive_data['flow_table_selected']
        self.maxflow = self.drive_data['test_maxflows'][1]
        self.defmaxflow = self.drive_data['default_maxflows'][0]
        self.colN2C_B_T = self.drive_data['flow_table_bytes_uptime']
        self.udp_port = self.drive_data['udp_ports']
        
    def __resetFlows(self, option):
        self.currflows.opr.selectResetFlows(option)
        time.sleep(2)
        Sel().alert('ok')
        time.sleep(2)
        Sel().alert('ok')
    
    def __parseBytes(self, byte):
        unit = re.findall(r'[A-Z\n]', byte)
        number = float(re.findall(r'\d+\.*\d*', byte)[0])
        if unit:
            if unit[0] == 'M':
                return number * 1024 * 1024
            elif unit[0] == 'K':
                return number * 1024
            else:
                return number
        else:
            return number
        
    def test_CurrentFlowsResetFlows(self):
        self.step.genStep("Verify current flows table is empty")
        assert_true(self.currflows.verifyCurrFlowsCount())
        self.step.genStep("Generate %d TCP flows" % self.num_flows)
        self.tgnfos = createAllTgInfos()
        sendTrafficsOnPortsByIperf(self.tgnfos[0], self.tgnfos[1], self.ports)
        self.step.genStep("Verify %d TCP flows are shown" % self.num_flows)
        assert_true(self.currflows.verifyCurrFlowsCount(expected=self.num_flows))
        flow_table_all = selColumns(self.currflows.ftb.getEntry(), self.colN2C)

        self.step.genStep("Verify 'Reset Selected'")
        self.currflows.ftb.selectEntry(self.selrow)
        flow_table_selected = []
        for row in self.selrow:
            flow_table_selected.append(flow_table_all[int(row)])
        self.__resetFlows("Reset Selected")
        exp_count = len(flow_table_all) - len(flow_table_selected)
        assert_true(self.currflows.verifyCurrFlowsCount(expected=exp_count))
        curr_flows = selColumns(self.currflows.ftb.getEntry(), self.colN2C)
        self.step.genStep("Verify the selected flows are removed from the table")
        assert_true(assertDeleted(flow_table_all, curr_flows, flow_table_selected))
        
        self.step.genStep("Verify 'Reset All Returned'")
        orig_flows = curr_flows
        self.currflows.flt.expand()
        self.currflows.flt.maxFlows(self.maxflow)
        self.currflows.flt.apply()
        flow_table_returned = selColumns(self.currflows.ftb.getEntry(), self.colN2C)
        self.__resetFlows("Reset All Returned")
        exp_count = exp_count - len(flow_table_returned)
        self.currflows.flt.maxFlows(self.defmaxflow)
        assert_true(self.currflows.verifyCurrFlowsCount(expected=exp_count))
        curr_flows = selColumns(self.currflows.ftb.getEntry(), self.colN2C)
        self.step.genStep("Verify the returned flows are removed from the table")
        assert_true(assertDeleted(orig_flows, curr_flows, flow_table_returned))
        
        self.step.genStep("Verify 'Reset All'")
        self.__resetFlows("Reset All")
        self.step.genStep("Verify all flows are removed from the table")
        assert_true(self.currflows.verifyCurrFlowsCount())
        
        self.step.genStep("Verify ICMP and UDP flows")
        pinging(self.tgnfos[0], self.tgnfos[1])
        sendTrafficsOnPortsByIperf(self.tgnfos[0], self.tgnfos[1], self.udp_port, protocol='udp')
        assert_true(self.currflows.verifyCurrFlowsCount(expected=2))
        time.sleep(10)
        self.currflows.flt.apply()
        flows_before = selColumns(self.currflows.ftb.getEntry(), self.colN2C_B_T)
        self.step.genStep("Reset all flows")
        self.__resetFlows("Reset All")
        self.step.genStep("Verify Bytes and Uptime are reset")
        self.currflows.flt.apply()
        flows_after = selColumns(self.currflows.ftb.getEntry(), self.colN2C_B_T)
        for i in range(len(flows_after)):
            bytes1 = self.__parseBytes(flows_before[i][0])
            bytes2 = self.__parseBytes(flows_after[i][0])
            self.step.genInfo("bytes1: %s, bytes2: %s" % (bytes1, bytes2))
            assert_true(bytes1 >= bytes2)
            
            time1 = int(re.findall(r'\d+', flows_before[i][1])[0])
            time2 = int(re.findall(r'\d+', flows_after[i][1])[0])
            self.step.genInfo("time1: %s, time2: %s" % (time1, time2))
            assert_true(time1 > time2)
            
        self.step.genStep("Re-establish %d TCP flows" % self.num_flows)
        orig_flows = selColumns(self.currflows.ftb.getEntry(), self.colN2C)
        sendTrafficsOnPortsByIperf(self.tgnfos[0], self.tgnfos[1], self.ports)
        self.step.genStep("Verify %d TCP flows are shown again" % self.num_flows)
        assert_true(self.currflows.verifyCurrFlowsCount(expected=self.num_flows+2))
        curr_flows = selColumns(self.currflows.ftb.getEntry(), self.colN2C)
        assert_true(assertInserted(orig_flows, curr_flows, flow_table_all))
    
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
