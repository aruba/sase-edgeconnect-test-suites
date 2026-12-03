import lab_credentials
import time
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
#from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
#import base64
#import requests
import re


class SystemVxoaLinkIntigrityTesttemp(SystemVxoaVRFTemp):
    """
    This is a template for Link Integrity Test cases
    author: Daneswari
    """

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("test setup")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'].endswith("ecva"):
                self.appa = app['nePk']
            elif app['hostName'].endswith("ecvb"):
                self.appb = app['nePk']
        self.appliance_nepks = [self.appa, self.appb]
        self.gmsrest = GmsRest()

        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.flow_count = 2
        self.flow_index = 0
        self.gms_beyond_941 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.4.1')
        self.spsessionA = ApplianceSession(self.sp1)
        self.beyond9600 = compareApplianceVersion(self.spsessionA, (lab_credentials.get('ip_0444')))
        self.appa_ip = self.tb_params["ecva-wan0-ip"]
        self.appb_ip = self.tb_params["ecvb-wan0-ip"]
        self.source_interface_label = self.drive_data['wan_labels'][0]
        self.source_interface = self.drive_data['interface'][0]
        self.priority_map = self.drive_data['priority_map'][0]
        self.map_name = self.drive_data['map_name'][0]
        self.init()

    def run_link_integrity_test(self,bw="1000",duration="10",testprogram="iperf",path="pass-through",dscp="any", tunnel_interface="wan0"):
        """
        :param bw:
        :param duration:
        :param testprogram:
        :param path: "pass-through/pass-through-unshaped/{'0.NE:"tunnel_id1", "1.NE:"tunnel_id2"'}"
        :param dscp:
        :return:
        """
        self.step.genStep("Run test with params:- bw:"+bw+" duration:"+duration+" testprogram:" +testprogram+ " path:"+str(path)+" dscp:"+dscp)
        if self.gms_beyond_941:
            data = {
            "nePks": [self.app1, self.app2],
            self.app1: {
                "bandwidth": bw,
                "path": path,
                "tunnelInterface": {
                    "name": tunnel_interface,
                    "ip": self.appa_ip
                    },
                "trafficClassId": "1"
                },
            self.app2: {
                "bandwidth": bw,
                "path": path,
                "tunnelInterface": {
                    "name": tunnel_interface,
                    "ip": self.appb_ip
                    },
                "trafficClassId": "1"
                },
            "duration": duration,
            "testProgram": testprogram,
            "DSCP": dscp,
            "customParameters": ""
            }
        else:
            data = {
                "nePks": [self.app1, self.app2],
                self.app1: {
                    "bandwidth": bw,
                    "path": path
                },
                self.app2: {
                    "bandwidth": bw,
                    "path": path
                },
                "duration": duration,
                "testProgram": testprogram,
                "DSCP": dscp,
                "customParameters": ""
            }

        if isinstance(path, dict):
            assert_not_equal(path, {}, "Issue with underlay tunnels")
            data[self.app1]["path"]=path[self.app1]
            data[self.app2]["path"]=path[self.app2]
            if self.gms_beyond_941:
                data[self.app1]["tunnelInterface"] = {
                    "name": path[self.app1],
                    "ip": self.appa_ip
                }
                data[self.app2]["tunnelInterface"] = {
                    "name": path[self.app2],
                    "ip": self.appb_ip
                }
        time.sleep(30)
        #postGmsRestSession("linkIntegrityTest/run", data)
        postGmsRestSession(GmsRestURL.LINKINTIGRITYTEST_RUN, data)
        time.sleep(5)

    def status_link_integrity_test(self, app):
        self.step.genInfo("get status of test %s" % app)
        #res = getGmsRestSession("linkIntegrityTest/status/1.NE") #self.appliance_nepks[0/1]
        res = getGmsRestSession(GmsRestURL.LINKINTIGRITYTEST_STATUS % app) #self.appliance_nepks[0/1]
        self.step.genInfo("status of test" +str(res))
        #return res['active'], res["result"]
        return res

    def wait_to_complete_test(self, delay = 5):
        """

        :param delay: 5 sec by default
        :return:
        """
        while(self.status_link_integrity_test(self.app1)["active"]):
            time.sleep(delay)
        while (self.status_link_integrity_test(self.app2)["active"]):
            time.sleep(delay)
        self.step.genInfo("tests are not running or test finished")

    def get_result_iperf(self, app):
        result = self.status_link_integrity_test(app)
        counter = 0
        while not ("Server Report" in result["result"] and not result['active']) and counter <= 5000:
            result = self.status_link_integrity_test(app)
            counter = counter+1
        res = result['result']
        self.step.genInfo("Final result.....:\n" + str(res))
        #res = self.status_link_integrity_test(app)['result']
        bytes, bps = re.search("Server Report.*\n.*  (.*)Bytes.*  (.*)bits/sec", res).group(1, 2)
        self.step.genInfo("Results: bytes: " + bytes + "and bps: " + bps)
        assert_true(float(bytes[:-1])>0, "Byes shouldn't be 0")
        assert_true(float(bps[:-1])>0, "bits per sec shouldn't be 0")

    def get_result_tcpperf(self, app):
        result = self.status_link_integrity_test(app)
        counter = 0
        while result['active']  and counter <= 5000:
            result = self.status_link_integrity_test(app)
            counter = counter + 1
        res = result['result']
        self.step.genInfo("Final result.....:\n" + str(res))
        #res = self.status_link_integrity_test(app)['result']
        #tx, rcv = re.search(".*Total bytes transmitted : (.*) bytes\nTotal bytes received : (.*) bytes", res).group(1, 2)
        tx, rcv = re.search(".*Total bytes transmitted\s+: (.*) bytes\nTotal bytes received\s+: (.*) bytes", res).group(1, 2)
        self.step.genInfo("bytes transmitted: " + tx + "Total bytes received: " + rcv)
        assert_true(int(tx)>0, "transmitted byte shouldn't be 0")
        assert_true(int(rcv)>0, "received byte shouldn't be 0")


    def config_overlay(self):
        self.step.genStep("Creating overlays")
        data = {'name': "TE783",
                     'wanPorts': {"primary": ['1', '2'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_TE783\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genInfo("Overlays created")
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

    def get_tunnel_ids(self, label):
        data = {
            "nePks": [
                self.appliance_nepks[0], self.appliance_nepks[1]
            ]
        }
        #res_data = postGmsRestSession("tunnels2/getTunnelsBetweenAppliances?limit=5&&&", data) #5 limit
        self.res_data = postGmsRestSession(GmsRestURL.GET_TUNNELS % "5", data) #5 limit
        return {ele["nePk"]: ele["id"] for ele in self.res_data if label in ele["alias"]}

    def get_tunnel_name(self, label):
        return {ele["nePk"]: ele["alias"] for ele in self.res_data if label in ele["alias"]}

    def verifyBuiltinPolicy(self, pthru_unshaped='FALSE', pthru_shaped='TRUE'):

        appliance_rest_data = getGmsRestSession(GmsRestURL.BUILT_IN_POLICY % self.app1)
        result = list((filter(lambda x: self.priority_map in x['priority'], appliance_rest_data['entries'])))
        self.step.genInfo("result: %s" % result)
        if result:
            assert_true(pthru_unshaped == result[0]["action"]['Passthrough-unshaped'], "Passthrough-unshaped value is not as expected in the appliance %s" % self.app1)
            #expected_string = "Passthrough-Shaped:%s" % (pthru_shaped)
            assert_true(pthru_shaped == result[0]["action"]['Passthrough-Shaped'], "Passthrough-Shaped value is not as expected in the appliance %s" % self.app1)
        else:
            assert_true(False, "Built in policy %s is not available in the appliance %s" % (self.priority_map , self.app1))

    def verifyTunbugOutput(self, session, pthru_unshaped=1, pthru_shaped="no"):

        res = session.execute("tunbug e4y")
        pattern = r"=PRIO:%s.*?pthru_shaped:(?:yes|no)" % self.priority_map # Match the priority map
        match = re.search(pattern, res, re.DOTALL)
        # Print the matched log entry
        if match:
            data = match.group(0)
            assert_true("pthru_en(unshaped):%s" % pthru_unshaped in data, "pthru_en(unshaped) value is not as expected in the appliance %s" % self.app1)
            assert_true("pthru_shaped:%s" % pthru_shaped in data, "pthru_shaped value is not as expected in the appliance %s" % self.app1)
        else:
            assert_true(False, "tunbug e4y deos not contains %s rule in the appliance %s" % (self.priority_map ,self.app1))

    def resetFlows(self):
        """
        Reset all flows
        """
        self.step.genStep("Reset flows.")
        for nepk in self.appliance_nepks:
            postGmsRestSession(GmsRestURL.FLOW_RESET % (nepk), {"spIds": []})

    def tearDown(self):

        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)