import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.gms_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import json


class SystemVxoaSystemStatefulSNATexceptionTemp(SystemVxoaVRFTemp,FlowsHelpers,object):
    """configureFirewallModeUnderDeployment
    system test automation template to configure common vrf,bio's,acl,sec policy methods

    author: Natasha
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp_names = ['ecva', 'ecvb']
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.spsession = ApplianceSession(self.sp1)
        self.tgs_name =['TGA','TGB']
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tab = "WAN SNAT"
        self.gmsrest = GmsRest()

    def configureAddressGroup(self, name=None, data=None, bulk=False, includedIps=None, excludedIps=None, includedGroups=None):
        """
        Configure address group

        :param name: name of address group. ex: AG1
        :type name: str
        :param includedIps: list of ip address to include. ex: ["<redacted-ip>/24"]
        :type includedIps: list
        :param excludedIps: list of ip address to exclude. ex: ["<redacted-ip>/24"]
        :type excludedIps:list
        :param IncludedGroups: list of address group to include. ex: ["AG1"]
        :type IncludedGroups:list
        """
        self.step.genInfo("Configure address group")
        if not data:
            data = {"name": name,
                    "type": "AG",
                    "rules":[{"includedIPs": includedIps,
                              "excludedIPs": excludedIps,
                              "includedGroups": includedGroups,
                              "comment":"Added by automation for scale testing"}]}
        if bulk:
            resp = postGmsRestSession(GmsRestURL.GMS_BULK_ADDRESS_GROUP_POST, data)
        else:
            resp = postGmsRestSession(GmsRestURL.GMS_ADDRESS_GROUP_POST, data)
        time.sleep(10)
        return resp

    def updateAddressGroup(self, name=None, data=None,includedIps=None, excludedIps=None, includedGroups=None):
        """
        Configure address group

        :param name: name of address group. ex: AG1
        :type name: str
        :param includedIps: list of ip address to include. ex: ["<redacted-ip>/24"]
        :type includedIps: list
        :param excludedIps: list of ip address to exclude. ex: ["<redacted-ip>/24"]
        :type excludedIps:list
        :param IncludedGroups: list of address group to include. ex: ["AG1"]
        :type IncludedGroups:list
        """
        self.step.genInfo("Configure address group")
        if not data:
            data = {"name": name,
                    "type": "AG",
                    "rules":[{"includedIPs": includedIps,
                              "excludedIPs": excludedIps,
                              "includedGroups": includedGroups,
                              "comment":"Added by automation for scale testing"}]}
        else:
            resp = putGmsRestSession(GmsRestURL.GMS_ADDRESS_GROUP_POST, data)
        time.sleep(10)
        return resp

    def deleteAddressGroup(self, name=None):
        """
        Retrive address group

        :param name: name of address group. ex: AG1
        :type name: str
        """
        return deleteGmsRestSession(GmsRestURL.GMS_ADDRESS_GROUP_DELETE % name)

    def deleteAllAddressGroup(self):
        """
        Delete all address group

        :param name: name of address group. ex: AG1
        :type name: str
        """
        self.step.genInfo("Delete all address group")
        ags = getGmsRestSession(GmsRestURL.GMS_ADDRESS_GROUP_GET)
        for ag in ags:
            print((ag['name']))
            self.deleteAddressGroup(ag['name'])

    def verifyAddressGroup(self, name=None):
        """
        Retrive and verify address group

        :param name: name of address group. ex: AG1
        :type name: str
        """
        flag = False
        ag = self.getAddressGroup()
        for i in ag:
            self.step.genInfo(i['name'])
            if i['name'] == name:
                flag = True
                break
        assert_true(flag, "Address group not found")


    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
        [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][
            0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def sendTraffic(self,tg,dst_ip):
        tg['tgsess'].execute("killall -9 ping")
        tg['tgsess'].execute("nohup ping %s  &" % dst_ip)

    def abortTraffic(self,tg):
        tg['tgsess'].execute("killall -9 ping")


    def configureFirewallModeUnderDeployment(self, sp,wan_interfaces='wan0', f_mode=0):
        self.step.genStep("Under deployment page change firewall mode for wan interfaces on appliance")
        old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        for intf in old_rest1['modeIfs']:
            if intf['ifName'] == wan_interfaces:
                intf['applianceIPs'][0]['harden'] = f_mode
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, sp)

    def after(self):
        pass

    def addpolicyroute(self, sp=None, spsession=None, tunnel="", map="map1"):
        self.step.genStep("Add policy route for tunnels.")
        spsession.execute("en")
        spsession.execute("no cli session paging enable")
        spsession.execute("no route-map map1 10")
        spsession.execute("write mem")
        response = spsession.execute("show tunnel brief")
        assert_true(tunnel in response, "Expected Tunnel not found")
        pattern = 'Tunnel ' + tunnel + r'.*'
        tun_name = re.search(pattern, response).group()
        tun_id = ((tun_name.split(" ")[1]).split("(")[1]).split(")")[0]
        policyroute_data = {
            "options": {
                "merge": "true",
                "activeMap": map,
                "templateApply": "false"
            },
            "data": {
                map: {
                    "self": map,
                    "prio": {
                        "10": {
                            "self": 10,
                            "comment": "",
                            "gms_marked": "false",
                            "match": {
                                "0": {"either_ip": (lab_credentials.get('ip_2069') + "/24")}

                            },
                            "set": {
                                "0": {
                                    "self": 0,
                                    "auto_ena": "false",
                                    "auto_mod": "default",
                                    "auto_overlay": 0,
                                    "auto_prefif": "none",
                                    "down_action": "pass-through",
                                    "drop_ena": "false",
                                    "passthru_ena": "false",
                                    "passthru_shape_ena": "true",
                                    "peer": "",
                                    "tun_pri": tun_id
                                }
                            }
                        }
                    }
                }
            }
        }
        appliancePostBySp(RestURL.ROUTE_MAPS, policyroute_data, sp)

    def tearDown(self):
        try:
            self.step.genStep("TearDown started")
            self.step.genStep("Abort traffic in tg's")
            for tg in self.tga_ses:
                self.ping_iperf_abort(src_tg=tg)
            for tg in self.tgb_ses:
                self.ping_iperf_abort(src_tg=tg)
            self.step.genStep("Delete vlan interfaces in tg's")
            self.config_tg_int(self.tg_sub_interface_list, self.ecva_sub_ip,self.tga_ses, action="del")
            self.config_tg_int(self.tg_sub_interface_list, self.ecvb_sub_ip,self.tgb_ses, action="del")
            self.step.genStep("Reset flows in appliances")
            self.spsessions[0].execute("active-flows reset-all")
            self.spsessions[1].execute("active-flows reset-all")
            self.delete_vrf_segments()
            self.disable_vrf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.del_acl()
            self.step.genStep("Restore Deployment page configuration in EC")
            appliancePostBySp(RestURL.DEPLOYMENT, self.eca_dep_data, self.sp1)
            appliancePostBySp(RestURL.DEPLOYMENT, self.ecb_dep_data, self.sp2)
            self.after()
            self.step.genStep("Close all sessions")
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.spsession))
            self.spsession.close()
            #logger.info("closing sp session done")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        # finally:
        #     pass



