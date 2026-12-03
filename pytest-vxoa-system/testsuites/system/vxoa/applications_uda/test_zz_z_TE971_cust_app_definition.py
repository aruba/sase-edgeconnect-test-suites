import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

pytestmark = [
    pytest.mark.test_zz_z_TE971_cust_app_definition,
    pytest.mark.systemtest_saas_user_define_application_vrf
]
class test_zz_z_TE971_cust_app_definition(SystemVxoaVRFTemp,TestCase):
    """
    Verify if appliances does not reboot on configuring UDA with TCP/UDP 65535
    TE-971 : Appliance reboots on configuring Custom Application Definition with TCP/UDP Port : 65535
    author: Nithya Veluswamy
    DEFECT: VXOA- 62201

    Steps:
    1. Verify appliance ECVA is reachable Initially.
    2. Create UDA with TCP Port 65535
    3. Verify if UDA is Created
    4. Check every 60 seconds for 10 times if appliance ECVA is reachable
    5. Check every 60 seconds for 10 times if appliance ECVB is reachable
    6. Send iperf TCP traffic form TGA1 to WANEM on port 65535
    7. Verify if application Name is resolved as 'TEST' for port TCP 65535 Traffic Flow
    8. Send iperf UDP traffic form TGA1 to WANEM on port 65535
    9. Verify if application Name is resolved as TEST1 for port UDP 65535 Traffic Flow
.    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.app_name1 = self.drive_data['app_name'][0]
        self.app_name2 = self.drive_data['app_name'][1]
        self.app_name3 = self.drive_data['app_name'][2]
        self.app1 = self.drive_data['app_and_port'][2]
        self.port = self.drive_data['app_and_port'][3]
        self.app2 =self.drive_data['app_and_port'][4]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.src_ip1 = self.tb_params['TG1_DPIP']
        self.src_ip2 = self.tb_params['TG5_DPIP']
        self.dst_ip1 = self.tb_params['wanem_eth1_ip']
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.sps = ApMgmGlobals.getallAppliance()
        self.protocol1 = '6'
        self.protocol2 = '17'
        self.flow_count=1
        self.flow_index = 0
        ssh_private_key = None
        self.tgs = []
        self.tgs = createSpecificTgInfos('autovrf3-tga1', 'full')
        self.wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        self.wanem_session = session.Wan_Emulator(self.wanems[0], ssh_private_key=ssh_private_key)
        self.tga_session = self.tgs[0]['tgsess']
        self.tgb_session = self.tgs[1]['tgsess']


    def test_zz_z_TE971_cust_app_definition(self):

        self.step.genStep("################## Verify Appliance ECVA is reachable Initially ################")
        op =  applianceGetBySp(RestURL.SCALARS,self.sps[0])
        if len(op) > 70:
            self.step.genInfo("Appliance Intact & Reachable")
        else:
            assert_true(False,"Appliance is not reachable")

        op = applianceGetBySp(RestURL.SCALARS, self.sps[1])
        if len(op) > 70:
            self.step.genInfo("Appliance Intact & Reachable")
        else:
            assert_true(False, "Appliance is not reachable")

        self.step.genStep("########### Create a UDA with TCP Port 65535 ##########################")
        data={"appType": 2, "port": self.port, "protocol": self.protocol1, "name": "TEST", "description": "",
              "priority": 100, "disabled": 'false', "monitor": 'false'}
        postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port,self.protocol1),data)

        time.sleep(10)
        self.step.genStep("########################## Chcek if UDA TEST is created ###########################")
        app_def_data = getGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_GET2)
        if app_def_data["65535"][0]['name'] == self.app_name2:
            self.step.genInfo("UDA TEST Created")

        self.step.genStep("########### Create a UDA with UDP Port 65535 ##########################")
        data = {"appType": 1, "port": self.port, "protocol": self.protocol2, "name": "TEST1", "description": "",
                "priority": 100,"disabled": 'false', "monitor": 'false'}
        postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol2), data)

        time.sleep(10)
        self.step.genStep("########################## Chcek if UDA TEST1 is created ###########################")
        app_def_data = getGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_GET2)
        if app_def_data["65535"][1]['name'] == self.app_name3:
            self.step.genInfo("UDA TEST1 Created")

        self.step.genStep("############ Check every 60 seconds for 10 times if appliance ECVA is reachable ##########")
        try:
            for i in range(10):
                self.step.genStep("Loop %s" % i)
                self.step.genStep("################## Verify Appliance ECVA Session after UDA Creation ############")
                op = applianceGetBySp(RestURL.SCALARS, self.sps[0])
                if len(op) > 10:
                    self.step.genInfo("Appliance ECVA Intact & Reachable")
                    time.sleep(60)
                else:
                    assert_true(False, "Appliance ECVA is not reachable")
                i = i+1
        except Exception as e:
            self.step.genWarning("Exception Raised : %s" % e)
            self.step.genWarning("Appliance ECVB Might Have got Rebooted because of VXOA-62201")
            assert_true(False,"Exception : %s" % e)

        self.step.genStep("Check every 60 seconds for 10 times if appliance ECVB is reachable")
        try:
            for i in range(10):
                self.step.genStep("Loop %s" % i)
                self.step.genStep("################## Verify Appliance ECVB Session after UDA Creation ############")
                op = applianceGetBySp(RestURL.SCALARS, self.sps[1])
                if len(op) > 10:
                    self.step.genInfo("Appliance ECVB Intact & Reachable")
                    time.sleep(60)
                else:
                    assert_true(False, "Appliance ECVB is not reachable")
        except Exception as e:
            self.step.genWarning("Exception Raised : %s" % e)
            self.step.genWarning("Appliance ECVB Might Have got Rebooted because of VXOA-62201")
            assert_true(False, "Exception : %s" % e)


        self.step.genStep("############# Traffic Verification for TCP ############")
        self.step.genStep("######## Send iperf TCP traffic form TGA1 to WANEM on port 65535 "
                          "Traffic Flow ############")
        self.sendallTraffic(src='autovrf3-tga1', dst='autovrf3-wanem', ping=False, tcp_ports=[self.port], udp_ports=[],
                            src_type='tg', dst_type='wanem', wanem_ip=self.dst_ip1,
                            src_ip=self.src_ip1, tcp_traffic_duration=2, output_file_name='temp',
                            save_output='yes')

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Application',
             'value': 'TEST (port-protocol)'
             }
        ]
        self.step.genStep("######### Verify if application Name is resolved as TEST for port TCP 65535 ########")
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip1, dst_ip=self.dst_ip1,
                              port=self.port, sp=self.sps[0], multiple_details=True,
                              expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.tga_session.execute("pkill iperf")
        self.tgb_session.execute("pkill iperf")
        self.wanem_session.execute("pkill iperf")

        time.sleep(5)

        self.step.genStep("############# Traffic Verification for UDP ############")
        self.step.genStep("######## Send iperf UDP traffic form TGA1 to WANEM on port 65535 ############")
        self.sendallTraffic(src='autovrf3-tga3', dst='autovrf3-wanem', ping=False, tcp_ports=[], udp_ports=[self.port],
                            src_type='tg', dst_type='wanem', wanem_ip=self.dst_ip1,
                            src_ip=self.src_ip2, tcp_traffic_duration=2, output_file_name='temp',
                            save_output='yes')
        expected_flow_details1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Application',
             'value': 'TEST1 (port-protocol)'
             }
        ]

        self.step.genStep("##### Verify if application Name is resolved as TEST1 for port UDP 65535 "
                          " Traffic Flow ######## ")
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip2, dst_ip=self.dst_ip1,
                              port=self.port, sp=self.sps[0], multiple_details=True,
                              expected_flow_details=expected_flow_details1, ended_flow=False))

    def tearDown(self):
        try:
            self.tga_session.execute("pkill iperf")
            self.tgb_session.execute("pkill iperf")
            self.wanem_session.execute("pkill iperf")
            self.step.genStep("##### Cleanup ######")
            self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
            self.step.genStep("######### Delete UDA TEST & TEST1 ############")
            deleteGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol1))
            deleteGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol2))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()
