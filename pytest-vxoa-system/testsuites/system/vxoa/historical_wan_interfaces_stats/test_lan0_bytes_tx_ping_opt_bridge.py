import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_auto,
    pytest.mark.historical_wan_interfaces_stats_bridge,
    pytest.mark.TestLan0BytesTXPingOptBridge,
    pytest.mark.skip()
]
class TestLan0BytesTXPingOptBridge(SystemVxoaHistoricalWanInterfacesStatsTemp, FlowsHelpers, TestCase):
    """
    VXOA-28177: Verify Interface Stats on bridge mode
    author: ytan
    """

    def init_sps(self):
        self.spa = "c"
        self.spb = "a"

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.init_sps()
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        # CLI Sessions for both appliances
        self.spsessions = list(map(lambda x: ApplianceSession(x), self.sps))
        self.tgs = [None, None]
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.spsessions_shell = ApplianceSession(self.sps[0])  # this is for shell command
        self.duration = 30  # 58 seconds
        self.tunnel_names = []
        self.deviation = 0.1
        self.tunnel_mode = "udp"

        self.interface_name = "lan0"  # wan0, wan1, lan0, lan1 ...

        self.protocol_type = "ping"  # ping, tcp, udp

        # optimized, pass-through, pass-through-unshaped
        self.traffic_type = "optimized"

        # bytes_tx,bytes_rx,pkts_tx,pkts_rx,ohead_bytes_tx,ohead_bytes_rx,ohead_pkts_tx,ohead_pkts_rx,fwdrops_bytes_tx,fwdrops_bytes_rx,fwdrops_pkts_tx,fwdrops_pkts_rx
        self.verify_field = "bytes_tx"

        self.port = self.drive_data['port']
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        self.init()

    def init(self):
        self.tgs = createSpecificTgInfos(["auto-tgc", "auto-tga"], params_match_rule="full")  # This name is from Components section
        self.tunnel_mode = "udp"
        self.interface_name = "lan0"  # wan0, wan1, lan0, lan1 ...
        self.protocol_type = "ping"  # ping, tcp, udp
        # optimized, pass-through, pass-through-unshaped
        self.traffic_type = "optimized"
        # bytes_tx,bytes_rx,pkts_tx,pkts_rx,ohead_bytes_tx,ohead_bytes_rx,ohead_pkts_tx,ohead_pkts_rx,fwdrops_bytes_tx,fwdrops_bytes_rx,fwdrops_pkts_tx,fwdrops_pkts_rx
        self.verify_field = "bytes_tx"
        self.tunnel_ip_pairs = [[self.tb_para["SP7_APPIP"], self.tb_para["SP1_APPIP"]]]
        self.server_ip = self.tb_para["TG1_DPIP"]

    def parseStatsFile(self, output):
        """
        output:
        ifname,traftype,bytes_tx,bytes_rx,pkts_tx,pkts_rx,ohead_bytes_tx,ohead_bytes_rx,ohead_pkts_tx,ohead_pkts_rx,fwdrops_bytes_tx,fwdrops_bytes_rx,fwdrops_pkts_tx,fwdrops_pkts_rx
        wan0,optimized traffic,42056,0,120,0,42056,0,120,0,0,0,0,0
        wan0,pass-through,136,0,2,0,0,0,0,0,0,0,0,0
        wan0,pass-through-unshaped,52,0,1,0,0,0,0,0,0,0,0,0
        wan0,all traffic,42244,0,123,0,42056,0,120,0,0,0,0,0
        wan1,optimized traffic,795,0,3,0,795,0,3,0,0,0,0,0
        wan1,pass-through,136,0,2,0,0,0,0,0,0,0,0,0
        wan1,pass-through-unshaped,52,0,1,0,0,0,0,0,0,0,0,0
        wan1,all traffic,983,0,6,0,795,0,3,0,0,0,0,0
        bvi0,optimized traffic,0,42056,0,120,0,42056,0,120,0,0,0,0
        bvi0,all traffic,0,42056,0,120,0,42056,0,120,0,0,0,0
        bvi1,optimized traffic,0,837,0,3,0,837,0,3,0,0,0,0
        bvi1,all traffic,0,837,0,3,0,837,0,3,0,0,0,0

        return:
        [[field_lists],
        [wan lists]]
        """
        result_list = []
        field_names = []
        file_lines = output.splitlines()

        assert_true(len(file_lines) >= 1)
        if file_lines[0].startswith("cat"):
            field_names = file_lines[1].split(",")
        else:
            field_names = file_lines[0].split(",")
        result_list.append(field_names)
        for i, monitor_line in enumerate(file_lines):
            if monitor_line.startswith(self.interface_name[:-1]):
                result_list.append(monitor_line.split(","))
        return result_list

    def test_Lan0BytesTXPingOptBridge(self):
        self.systemVxoaHistoricalWanInterfacesStatsTemp()


