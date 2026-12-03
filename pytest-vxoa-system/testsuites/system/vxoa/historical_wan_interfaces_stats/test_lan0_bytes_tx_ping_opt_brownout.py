import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_offshore7,
    pytest.mark.historical_wan_interfaces_stats,
    pytest.mark.TestLan0BytesTXPingOptBrownOut
]
class TestLan0BytesTXPingOptBrownOut(SystemVxoaHistoricalWanInterfacesStatsTemp, FlowsHelpers, TestCase):
    """
    VXOA-28281: Verify Interface stats with Brownout condition
    author: ytan
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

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
        self.tunnel_ip_pairs = []
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.spsessions_shell = ApplianceSession(self.sps[0])  # this is for shell command
        self.duration = 30  # 58 seconds
        self.tunnel_names = []
        self.deviation = 0.1
        self.tunnel_mode = "udp"

        self.interface_name = "wan0"  # wan0, wan1, lan0, lan1 ...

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
        self.tgs = createSpecificTgInfos(["offshore7-tga", "offshore7-tgb"], params_match_rule="full")  # This name is from Components section
        self.tunnel_mode = "udp"
        self.interface_name = "lan0"  # wan0, wan1, lan0, lan1 ...
        self.protocol_type = "ping"  # ping, tcp, udp
        # optimized, pass-through, pass-through-unshaped
        self.traffic_type = "optimized"
        # bytes_tx,bytes_rx,pkts_tx,pkts_rx,ohead_bytes_tx,ohead_bytes_rx,ohead_pkts_tx,ohead_pkts_rx,fwdrops_bytes_tx,fwdrops_bytes_rx,fwdrops_pkts_tx,fwdrops_pkts_rx
        self.verify_field = "bytes_tx"
        self.server_ip = self.tb_para["TG2_DPIP"]
        self.bonding_policy = 1
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def before(self):
        pass

    def __add_Apply_Overlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep("Delete all route policies.")
        map(lambda x: deleteRoutePolicies(x), self.spsessions)

        self.step.genStep("Add acl on both appliances.")
        sp_version = getApplianceVersion(self.spsessions[0])
        self.step.genStep('Get spa version: %s' % sp_version)
        self.acl_name = genRandomChar("alphabet", 8)
        if sp_version == '8.0':
            for spsession in self.spsessions:
                spsession.execute('no access-list %s' % self.acl_name)
                spsession.execute("access-list sdwan_acl 10 permit protocol ip any-ipv4 any-ipv4")
        else:
            for spsession in self.spsessions:
                spsession.execute('no access-list %s' % self.acl_name)
                spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' and apply it to appliances." % (self.ol))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": self.ol, "match": {"acl": self.acl_name},
                'boostTraffic': False,
                "bondingPolicy": self.bonding_policy,
                "overlayFallbackOption": 2,
                "useBackupOnBrownout": True,
                "brownoutThresholds": {
                    "loss": 5,
                    "latency": 5,
                    "jitter": 5
                },
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels'][1]]]}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=3)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

    def test_Lan0BytesTXPingOptBrownOut(self):
        self.before()
        if self.protocol_type == "ping":
            self.protocol_type = "icmp"

        self.__add_Apply_Overlay()

        self.send_Verify_Traffic(self.tgs[1], self.tgs[0])
        self.after()


