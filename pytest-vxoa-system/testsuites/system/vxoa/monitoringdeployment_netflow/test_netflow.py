import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.monitoringdeployment_netflow,
    pytest.mark.TestNetflow,
    pytest.mark.skip()
]
class TestNetflow(TestCase):
    """
    vxoa-2987:Test Case-1: Netflow from Webui/CLI
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.clt = self.drive_data['collector']
        self.port = self.drive_data['port']
        datadir = self.drive_data['datadir'][0]
        self.cmd_rm = self.drive_data['cmd_rm'][0] % datadir
        self.cmd_nfcapd = self.drive_data['cmd_nfcapd'][0] % (datadir, self.clt[1])
        self.cmd_nfdump = self.drive_data['cmd_nfdump'][0] % datadir
        self.cmd_killall = self.drive_data['cmd_killall'][0]
        self.tg_info = createAllTgInfos()
        # Netflow collector <redacted-ip> was installed with software "nfdump"
        # Get the session of netflow collector, run "nfcapd" daemon and check netflow data via this session
        self.clt_session = session.Traffic_Generator({'mgmt_addr':self.clt[0], 'login':self.clt[2], 'password':self.clt[3]})
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        
    def test_Netflow(self):
        self.step.genStep('Enable "Flow Exporting".')
        printCliError(self.spsession.execute("flow-export enable"))
        
        self.step.genStep('Enable all traffic types.')
        for traffic_type in ['wan-tx', 'wan-rx', 'lan-tx', 'lan-rx']:#[Outbound WAN, Inbound WAN, Inbound LAN, Outbound LAN]
            printCliError(self.spsession.execute("flow-export traffic-type %s" % traffic_type))
        
        self.step.genStep('Add valid Netflow collector IP: %s, Port: %s.' % (self.clt[0], self.clt[1]))
        # ip: <redacted-ip>, port: 2055
        printCliError(self.spsession.execute("flow-export destination 1 %s %s" % (self.clt[0], self.clt[1])))
        
        # rm -rf /data/netflow
        self.step.genStep('Clear data directory in netflow collector.')
        self.clt_session.execute(self.cmd_rm)
        # Create the directory in case it doesn't exist.
        self.clt_session.execute("mkdir %s" % self.drive_data['datadir'][0])

        # nfcapd -D -t 60 -l /data/netflow -p 2055
        # All flows are sent to port 2055 from appliance and stored into a single file every 60 seconds under directory /data/netflow
        self.step.genStep('Setup netflow collector to listen on port "%s".' % self.clt[1])
        self.clt_session.execute(self.cmd_nfcapd)
        
        self.step.genStep('Generate traffic between TGs.')
        sendTrafficsOnPortsByIperf(self.tg_info[0], self.tg_info[1], self.port)
        
        # Wait 3 minutes to let netflow collector collects enough flow data
        self.step.genStep('Wait for 3 minutes.')
        time.sleep(180)
        
        # Read all files from directory /data/netflow
        # nfdump -R /data/netflow
        # Date first seen          Duration Proto      Src IP Addr:Port          Dst IP Addr:Port   Packets    Bytes Flows
        # 2015-02-04 09:15:22.901    34.459 TCP          <redacted-ip>:5085  ->        <redacted-ip>:45113     8688   856294     1
        # 2015-02-04 09:15:57.360     0.000 TCP          <redacted-ip>:45113 ->        <redacted-ip>:5085     16247   856294     1
        # 2015-02-04 09:15:57.360     0.000 TCP          <redacted-ip>:45113 ->        <redacted-ip>:5085     3.3 M  291.0 M     1
        # 2015-02-04 09:15:57.360     0.000 TCP          <redacted-ip>:5085  ->        <redacted-ip>:45113    3.3 M  291.0 M     1
        # Summary: total flows: 4, total bytes: 583698332, total packets: 6604663, avg bps: 135511380, avg pps: 191667, avg bpp: 88
        # Time window: 2015-02-04 09:15:22 - 2015-02-04 09:15:57
        # Total flows processed: 4, Blocks skipped: 0, Bytes read: 344
        # Sys: 0.000s flows/second: 4004.0     Wall: 0.000s flows/second: 21390.4
        self.step.genStep('Get the traffic data collected by netflow collector.')
        data = self.clt_session.execute(self.cmd_nfdump)
        self.step.genInfo(data)
        
        # Verify "src_ip:src_port" and "dst_ip" can be located in a line
        self.step.genStep('Verify the data contains the flow info.')
        data_list = data.split('\r\n')
        exp_src = self.tg_info[1]['datapath_ip'].strip()
        exp_dst = "%s:%s" % (self.tg_info[0]['datapath_ip'].strip(), self.port[0])
        exp_line = [x for x in data_list if exp_src in x and exp_dst in x]
        self.step.genInfo(exp_line)
        assert_true(exp_line)
        
    def tearDown(self):
        try:
            self.step.genStep("Restore all settings.")
            abortSendTrafficsByIperf(self.tg_info[0], self.tg_info[1])
            clearAllTgInfos(self.tg_info)
            self.clt_session.execute(self.cmd_killall) # killall -9 nfcapd
            self.clt_session.execute(self.cmd_rm) # rm -rf /data/netflow
            self.clt_session.close()
            for traffic_type in ['wan-rx', 'lan-tx', 'lan-rx']:#[Inbound WAN, Inbound LAN, Outbound LAN]
                printCliError(self.spsession.execute("no flow-export traffic-type %s" % traffic_type))
            printCliError(self.spsession.execute("no flow-export destination 1"))
            printCliError(self.spsession.execute("flow-export disable"))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.close()
