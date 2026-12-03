import lab_credentials
import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemVxoaSaasUdaTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a VRF template for saas user define applications testcases

    author: mchavda
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.BIO1 = self.drive_data["BIO"][0]
        self.BIO2 = self.drive_data["BIO"][1]
        self.ports = self.drive_data['ports']
        self.dnat_rule_id = self.drive_data['dnat_rule_id']
        self.snat_ip = self.drive_data['snat_ip']
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        self.tgs_name=[self.traffic_src1, self.traffic_src2, self.traffic_dst1, self.traffic_dst2]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip = self.tgs[0]['datapath_ip']
        self.src_ip1 = self.tgs[0]['datapath_ip']
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.src_ip2 = self.tgs[1]['datapath_ip']
        self.dst_sess1 = self.tgs[2]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip = self.tgs[2]['datapath_ip']
        self.dst_ip1 = self.tgs[2]['datapath_ip']
        self.dst_sess2 = self.tgs[3]['tgsess']
        self.all_dst_sess.append(self.dst_sess2)
        self.dst_ip2 = self.tgs[3]['datapath_ip']

        self.nepks = [self.getApplianceID(self.sp1['name']), self.getApplianceID(self.sp2['name'])]

        self.router_id1 = self.drive_data['router_id'][0]
        self.router_id2 = self.drive_data['router_id'][1]
        self.beyond9000 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0386')))
        self.beyond9400 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0429')))
        self.beyond9500 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0439')))
        self.beyond9520 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0441')))
        self.beyond9600 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0444')))
        self.tunnel_ipsec_udp = self.drive_data['tunnel_mode'][0]
        self.internet_ip = self.drive_data['internet_ip'][0]
        self.boost = self.drive_data['boost'][0]
        self.optimization_prio_1 = self.drive_data['optimization_prio'][0]
        self.saasid = self.drive_data['saas_id'][0]
        self.saasid_2 = self.drive_data['saas_id'][1]
        self.saasid_3 = self.drive_data['saas_id'][2]
        self.saasid_4 = self.drive_data['saas_id'][3]
        self.saasid_5 = self.drive_data['saas_id'][4]
        self.saasid_6 = self.drive_data['saas_id'][5]
        self.saasid_7 = self.drive_data['saas_id'][6]
        self.saasid_8 = self.drive_data['saas_id'][7]
        self.saasid_9 = self.drive_data['saas_id'][8]
        self.saasid_10 = self.drive_data['saas_id'][9]
        self.saasid_11 = self.drive_data['saas_id'][10]
        self.saasid_12 = self.drive_data['saas_id'][11]
        self.saasid_13 = self.drive_data['saas_id'][12]

        self.appName = self.drive_data['saas_appname'][0]
        self.appName_2 = self.drive_data['saas_appname'][1]
        self.appName_3 = self.drive_data['saas_appname'][2]
        self.appName_4 = self.drive_data['saas_appname'][3]
        self.appName_5 = self.drive_data['saas_appname'][4]
        self.appName_6 = self.drive_data['saas_appname'][5]
        self.appName_7 = self.drive_data['saas_appname'][6]
        self.appName_8 = self.drive_data['saas_appname'][7]
        self.appName_9 = self.drive_data['saas_appname'][8]
        self.appName_10 = self.drive_data['saas_appname'][9]
        self.appName_11 = self.drive_data['saas_appname'][10]
        self.appName_12 = self.drive_data['saas_appname'][11]
        self.appName_13 = self.drive_data['saas_appname'][12]

        self.domain = self.drive_data['app1_domain'][0]
        self.domain_2 = self.drive_data['app2_domain'][0]
        self.domain_3 = self.drive_data['app3_domain'][0]
        self.domain_4 = self.drive_data['app4_domain'][0]
        self.domain_5 = self.drive_data['app5_domain'][0]
        self.domain_6 = self.drive_data['app6_domain'][0]
        self.domain_7 = self.drive_data['app7_domain'][0]
        self.domain_8 = self.drive_data['app8_domain'][0]
        self.domain_9 = self.drive_data['app9_domain'][0]
        self.domain_10 = self.drive_data['app10_domain'][0]
        self.domain_11 = self.drive_data['app11_domain'][0]
        self.domain_12 = self.drive_data['app12_domain'][0]
        self.domain_13 = self.drive_data['app13_domain'][0]

        self.domain_ping = self.drive_data['app1_domain'][1]
        self.domain_2_ping = self.drive_data['app2_domain'][1]
        self.domain_3_ping = self.drive_data['app3_domain'][1]
        self.domain_4_ping = self.drive_data['app4_domain'][1]
        self.domain_5_ping = self.drive_data['app5_domain'][1]
        self.domain_6_ping = self.drive_data['app6_domain'][1]
        self.domain_7_ping = self.drive_data['app7_domain'][1]
        self.domain_8_ping = self.drive_data['app8_domain'][1]
        self.domain_9_ping = self.drive_data['app9_domain'][1]
        self.domain_10_ping = self.drive_data['app10_domain'][1]
        self.domain_11_ping = self.drive_data['app11_domain'][1]
        #self.domain_12_ping = self.drive_data['app12_domain'][1]
        self.domain_13_ping = self.drive_data['app13_domain'][1]
        '''
        byjus.com subnet and reachableIp(below)
        '''
        import re
        #op1 = self.tgs[0]['tgsess'].execute("ping -c 5 www.byjus.com")
        #app1_ips_obj = re.search("^PING byjus.com \((\d+\.\d+\.\d+\.\d+)\)",op1)

        op1 = self.allspsessions[0].execute("ping -c 5 www.byjus.com")
        app1_ips_obj = re.search("PING (\S+)", op1)
        app1_ips = app1_ips_obj.group(1)

        self.subnet_1 = '.'.join(app1_ips.split(".")[:3]) + ".0/24"
        self.reachableIp_1 = app1_ips
        #self.subnet_1 = '.'.join(self.drive_data['app1_ips'][0].split(".")[:3]) + ".0/24"
        #self.reachableIp_1 = self.drive_data['app1_ips'][0]
        # self.subnet_112 = '.'.join(self.drive_data['app1_ips'][1].split(".")[:3]) + ".0/24"
        # self.reachableIp_112 = self.drive_data['app1_ips'][1]
        '''
        yahoo's subnet and reachableIp(below)
        '''
        #self.subnet_111 = "<redacted-ip>/16"
        self.subnet_2 = self.drive_data['app2_ips'][0] + "/32"
        self.subnet_3 = self.drive_data['app2_ips'][1] + "/32"
        self.subnet_4 = self.drive_data['app2_ips'][2] + "/32"
        self.subnet_21 = self.drive_data['app2_ips'][3] + "/32"
        self.subnet_31 = self.drive_data['app2_ips'][4] + "/32"
        self.subnet_41 = self.drive_data['app2_ips'][5] + "/32"
        #self.reachableIp_111 = "<redacted-ip>"
        self.reachableIp_2 = self.drive_data['app2_ips'][0]
        self.reachableIp_3 = self.drive_data['app2_ips'][1]
        self.reachableIp_4 = self.drive_data['app2_ips'][2]
        self.reachableIp_21 = self.drive_data['app2_ips'][3]
        self.reachableIp_31 = self.drive_data['app2_ips'][4]
        self.reachableIp_41 = self.drive_data['app2_ips'][5]
        '''
        athenahealth's subnet and reachableIp(below)
        '''
        self.subnet_6 = '.'.join(self.drive_data['app3_ips'][0].split(".")[:3]) + ".0/24"
        self.reachableIp_6 = self.drive_data['app3_ips'][0]
        '''
        incapsula.com's subnet and reachableIP(below)
        '''
        self.subnet_10 = '.'.join(self.drive_data['app4_ips'][0].split(".")[:3]) + ".0/24"
        self.subnet_101 = '.'.join(self.drive_data['app4_ips'][1].split(".")[:3]) + ".0/24"
        self.reachableIp_10 = self.drive_data['app4_ips'][0]
        self.reachableIp_101 = self.drive_data['app4_ips'][1]
        '''
        constantcontact.com's subnet and reachableIP(below)
        '''
        self.subnet_11 = '.'.join(self.drive_data['app5_ips'][0].split(".")[:2]) + ".0.0/16"
        self.reachableIp_11 = self.drive_data['app5_ips'][0]
        '''
        bluejeans.com's subnet and reachableIP(below)
        '''
        self.subnet_12 = '.'.join(self.drive_data['app6_ips'][0].split(".")[:2]) + ".0.0/16"
        self.subnet_121 = '.'.join(self.drive_data['app6_ips'][1].split(".")[:2]) + ".0.0/16"
        self.reachableIp_12 = self.drive_data['app6_ips'][0]
        self.reachableIp_121 = self.drive_data['app6_ips'][1]
        '''
        flipkart.com's subnet and reachableIP(below)
        '''
        self.subnet_13 = '.'.join(self.drive_data['app7_ips'][0].split(".")[:3]) + ".0/24"
        self.subnet_131 = '.'.join(self.drive_data['app7_ips'][1].split(".")[:3]) + ".0/24"
        self.reachableIp_13 = self.drive_data['app7_ips'][0]
        self.reachableIp_131 = self.drive_data['app7_ips'][1]
        '''
        leafgroup.com's subnet and reachableIP(below)
        '''
        self.subnet_14 = '.'.join(self.drive_data['app8_ips'][0].split(".")[:2]) + ".0.0/16"
        self.reachableIp_14 = self.drive_data['app8_ips'][0]
        '''
        jd.com's subnet and reachableIP(below)
        '''
        self.subnet_15 = '.'.join(self.drive_data['app9_ips'][0].split(".")[:3]) + ".0/24"
        self.subnet_16 = '.'.join(self.drive_data['app9_ips'][1].split(".")[:2]) + ".0.0/16"
        self.subnet_151 = '.'.join(self.drive_data['app9_ips'][2].split(".")[:2]) + ".0.0/16"
        self.subnet_161 = '.'.join(self.drive_data['app9_ips'][3].split(".")[:3]) + ".0/24"
        self.reachableIp_15 = self.drive_data['app9_ips'][0]
        self.reachableIp_16 = self.drive_data['app9_ips'][1]
        self.reachableIp_151 = self.drive_data['app9_ips'][2]
        self.reachableIp_161 = self.drive_data['app9_ips'][3]
        '''
        stackexchange.com's subnet and reachableIP(below)
        '''
        self.subnet_18 = '.'.join(self.drive_data['app10_ips'][0].split(".")[:3]) + ".0/24"
        self.subnet_181 = '.'.join(self.drive_data['app10_ips'][1].split(".")[:3]) + ".0/24"
        self.subnet_182 = '.'.join(self.drive_data['app10_ips'][2].split(".")[:3]) + ".0/24"
        self.subnet_183 = '.'.join(self.drive_data['app10_ips'][3].split(".")[:3]) + ".0/24"
        self.reachableIp_18 = self.drive_data['app10_ips'][0]
        self.reachableIp_181 = self.drive_data['app10_ips'][1]
        self.reachableIp_182 = self.drive_data['app10_ips'][2]
        self.reachableIp_183 = self.drive_data['app10_ips'][3]
        '''
        cisco.com's subnet and reachableIP(below)
        '''
        self.subnet_19 = '.'.join(self.drive_data['app11_ips'][0].split(".")[:3]) + ".0/24"
        self.reachableIp_19 = self.drive_data['app11_ips'][0]

        self.subnet_20 = '.'.join(self.drive_data['app13_ips'][0].split(".")[:3]) + ".0/24"
        self.subnet_201 = '.'.join(self.drive_data['app13_ips'][1].split(".")[:3]) + ".0/24"
        self.reachableIp_20 = self.drive_data['app13_ips'][0]
        self.reachableIp_201 = self.drive_data['app13_ips'][1]

        self.tunnel_ecva = "to_{}-ecva_{}".format(self.traffic_src1.split('-')[0], self.BIO2)
        self.tunnel_ecvb = "to_{}-ecvb_{}".format(self.traffic_src1.split('-')[0], self.BIO2)
        self.passthrough_inet1 = "Passthrough_INET1_{}".format(self.BIO2)

        self.tunnel_ecva_catchall = "to_{}-ecva_{}".format(self.traffic_src1.split('-')[0], self.BIO1)
        self.tunnel_ecvb_catchall = "to_{}-ecvb_{}".format(self.traffic_src1.split('-')[0], self.BIO1)
        self.passthrough_inet1_catchall = "Passthrough_INET1_{}".format(self.BIO1)

        if self.beyond9000:
            self.flow_dst_domain = self.drive_data['flow_dst_domain'][0]
        else:
            self.flow_dst_domain = self.drive_data['flow_dst_domain'][2]

        if self.beyond9000:
            self.dns = {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain',
                   'value': self.domain_ping + " " + self.flow_dst_domain}
            if self.beyond9520:
                self.dns = {'section': 'AVC/DNS', 'sub_section': 'DNS',
                        'flow_field': 'First Packet Dst Domain',
                        'value': self.domain_ping}
        else:
            self.dns = {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'IP2 Domain',
                   'value': self.domain_ping}

        self.ca_rsa_data = {"config":
            {"signing":
                {self.drive_data['signing_key'][0]: {
                    "cert": self.drive_data['cert'][0],
                    "key": self.drive_data['key'][0]}},
                    "cert-substitution": True, "builtin_signing": False}}

        self.wan_labels_id = self.get_label_id()
        self.MPLS1 = self.wan_labels_id[self.drive_data['all_wan_labels'][0]]
        self.INET1 = self.wan_labels_id[self.drive_data['all_wan_labels'][2]]

        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def verifyActiveDomainCli(self, domain=None):
        self.step.genStep("log on spa,in the shell mode,send command tunbug hs and check active domains.")
        if domain is None:
            domain = self.domain
        data_activeDomains = self.allspsessions[0].execute("tunbug hs")
        domains_data = ' '.join(data_activeDomains.split())
        assert_true(True if domain in domains_data else False)

    def verifyTunnelsUpCount(self, sp, expected_tunnels, mode=None, port=None):
        self.step.genStep("Verify tunnel up count")
        if mode is None:
            mode = self.tunnel_ipsec_udp
        count2 = 0
        tun_ipsec = 0
        for index in range(300):
            tunnel_ids = applianceGetBySp(RestURL.TUNNELALLIDS, sp)
            tunnels = [x for x in tunnel_ids if x.startswith("tunnel_")]
            if len(tunnels) == expected_tunnels:
                tun_up = appliancePostBySp(RestURL.GETSTATEMULTIPLETUNNELS, tunnels, sp)
                count1 = 0
                for i in list(tun_up.values()):
                    if 'Up' in i['oper']:
                        count1 += 1
                if count1 == expected_tunnels:
                    tun_ipsec = appliancePostBySp(RestURL.GETMULTIPLETUNNELS, tunnels, sp)
                    count2 = 0
                    for i in list(tun_ipsec.values()):
                        if mode == i['mode']:
                            if port:
                                if str(port) == i['ipsec_udp_dport'] == i['ipsec_udp_sport']:
                                    count2 += 1
                            else:
                                count2 += 1
                    if count2 == expected_tunnels:
                        self.step.genInfo(tun_up)
                        break
            time.sleep(10)
        if count2 == expected_tunnels:
            self.step.genInfo("Tunnels expected: %s, actual: %s" % (expected_tunnels, len(tun_ipsec)))
            return tunnels
        else:
            self.step.genInfo("Tunnels expected: %s, actual: %s" % (expected_tunnels, len(tun_ipsec)))

    def verifyOptimizationPolicy(self, sps=None, id=None):
        self.step.genStep("Verify Ssl protocol acceleration enabled on optimization policies page")
        if sps is None:
            sps = self.sps
        if id is None:
            id = self.optimization_prio_1
        for sp in sps:
            opt_policies = applianceGetBySp(RestURL.OPTIMIZATION_MAPS, sp)
            assert_true(opt_policies['data']['map1']['prio'][id]['set']['0']['proxy_type'] == 'ssl', "ssl protocol acceleration not enable on optimization policies page of %s" % sp['name'])

    def addSubnet(self, sp=None, data=None, metric=40):
        self.step.genStep("Add subnet under route page")
        if sp is None:
            sp = self.sp2
        if data is None:
            data = {"prefix": {("0.0.0.0/0"): {"nhop": {self.internet_ip: {"interface": {self.dep_interfaces[1]: {"dir": "ANY", "metric": metric}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, data, sp)
        time.sleep(5)
        routeTable = applianceGetBySp(RestURL.SUBNETS3_CONFIGURED, sp)
        self.step.genInfo(routeTable)

    def delSubnets(self, sp=None, subnets=None):
        self.step.genStep("Delete subnet under route page")
        if sp is None:
            sp = self.allspsessions[1]
        if subnets is None:
            if self.beyond9000:
                subnets = [('no subnet 0.0.0.0/0 segment Default nexthop %s interface %s') % (self.internet_ip, self.dep_interfaces[1])]
            else:
                subnets = [('no subnet 0.0.0.0/0 nexthop %s interface %s') % (self.internet_ip, self.dep_interfaces[1])]
        list(map(lambda x: sp.execute(x), subnets))

    def addUserdefinedSaasApplication(self, app_name=None, saasid=None, domain=None, address=None, data=None):
        self.step.genStep("Add the new SaaS application definition in GMS.")
        if app_name is None:
            app_name = self.appName
        if saasid is None:
            saasid = self.saasid
        if domain is None:
            domain = self.domain
        if address is None:
            address = [{"subnet": self.subnet_1, "reachableIp": self.reachableIp_1, "pingMethod": "TCP", "pingPort": 443}]
                      # {"subnet": self.subnet_112, "reachableIp": self.reachableIp_112, "pingMethod": "TCP", "pingPort": 443}]
        if data is None:
            data = {
                "saasId": saasid,
                "mark": 1,
                "name": app_name,
                "application": app_name,
                "appType": 7,
                "addresses": address,
                "domains": [domain]
            }
        postGmsRestSession(GmsRestURL.APPLICATION_DEFINATION % saasid, data)

    def deleteGmsUserdefinedSaasApplication(self, saasid=None):
        self.step.genStep("Delete SaaS application definition in GMS.")
        if saasid is None:
            saasid = self.saasid
        try:
            deleteGmsRestSession(GmsRestURL.APPLICATION_DEFINATION % saasid)
        except urllib.error.HTTPError as e:
            self.step.genInfo('HTTPError = ' + str(e.code))
            self.step.genInfo('HTTPError = ' + str(e.reason))

    def verifyUDAonGMs(self, saas_id=None, application=None):
        self.step.genStep("Verify the newly added user define SaaS on GMS")
        if saas_id is None:
            saas_id = self.saasid
        if application is None:
            application = self.appName
        for i in range(10):
            userdefine_saas = getGmsRestSession(GmsRestURL.APPLICATION_DEFINATION_UDA)
            if saas_id in list(userdefine_saas.keys()):
                if userdefine_saas[saas_id]['application'] == application:
                    uda = userdefine_saas[saas_id]['application']
                    break
            time.sleep(10)
        assert_equal(uda, application, "Application id %s not listed in application defination" % saas_id)

    def synchronizeApplianceConfiguration(self):
        self.step.genStep("synchronize spa and spb on gms.")
        postGmsRestSession(GmsRestURL.APPLIANCE_RESYNC, {"nePks": self.nepks})

    def verifyAppSync(self, sp, saas_id=None, find=True):
        self.step.genStep("Verify saas application in %s " % sp['name'])
        if saas_id is None:
            saas_id = self.saasid
        for i in range(32):
            spa_saas_data = applianceGetBySp(RestURL.CLOUD_APPLICATIONS_CONFIG, sp)
            if find:
                self.step.genInfo("Verify saas application id:%s reflected in %s " % (saas_id, sp['name']))
                if spa_saas_data.get('application'):
                    if saas_id in list(spa_saas_data['application'].keys()):
                        break
                time.sleep(10)
            else:
                self.step.genInfo("Verify saas application id:%s removed in %s " % (saas_id, sp['name']))
                if spa_saas_data.get('application'):
                    if spa_saas_data['application'].get(saas_id) is None:
                        break
                else:
                    break
                time.sleep(10)

    def verifyAppMonitor(self, sp, app=None, domain=None, ip_addr=None, rtt=None):
        self.step.genStep("Verify application name, domain and IP address on appliance ")
        if app is None:
            app = self.appName
        if domain is None:
            domain = self.domain
        if ip_addr is None:
            ip_addr = [self.reachableIp_1]
        self.step.genStep("Verify application {}, {} and {} on appliance ".format(app, domain, ip_addr))
        flag = False
        for i in range(13):
            monitoring_data = applianceGetBySp(RestURL.CLOUD_APPLICATIONS_MONITOR, sp)
            for data in monitoring_data['subnets']:
                if app == data['application'] and domain == data['domain']:
                    for ip in ip_addr:
                        if ip == data['ip_addr']:
                    #if ip_addr == data['ip_addr']:
                            if rtt is not None:
                                if data['rttState'] > 0:
                                    flag = True
                                    break
                            else:
                                flag = True
                                break
            if flag:
                break
            time.sleep(10)
        if not flag:
            assert_true(False)

    def configureBoostLicenseUnderDeployment(self, boost=None, boost_flag=None):
        self.step.genStep("Under deployment page configure boost on appliances")
        if boost is None:
            boost = self.boost
        if boost_flag is None:
            boost_flag = True
        for sp in self.sps:
            deployment_rest = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            deployment_rest['sysConfig']['license']['ecBoostBW'] = boost
            deployment_rest['sysConfig']['license']['ecBoost'] = boost_flag
            appliancePostBySp(RestURL.DEPLOYMENT, deployment_rest, sp)

    def interfaceConfig(self, sp, interface, state=True):
        self.step.genStep("{0} {1} interface on {2} apppliance".format(state, interface, sp['name']))
        interface_data = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)
        int_data = copy.deepcopy(interface_data)
        for ind,info in enumerate(int_data['ifInfo']):
            if info['ifname'] == interface:
                int_data['ifInfo'][ind]['admin'] = state
        appliancePostBySp(RestURL.NETWORK_INTERFACES, int_data, sp)

    def sendCurlTraffic(self, tg=None, domain=None, multiTry=False):
        self.step.genStep("Start https traffic using curl from tga")
        if tg is None:
            tg = self.src_sess1
        if domain is None:
            domain = self.domain_ping
        if multiTry:
            for i in range(5):
                openssl_data = tg.execute("curl -I -k https://%s &" % domain)
                self.step.genInfo(openssl_data)
        else:
            openssl_data = tg.execute("curl -I -k https://%s &" % domain)
            self.step.genInfo(openssl_data)
        time.sleep(5)

    def sendTraffic(self, tg=None, domain=None):
        self.step.genStep("Start openssl traffic from tga")
        if tg is None:
            tg = self.src_sess1
        if domain is None:
            domain = self.domain_ping
        openssl_data = tg.execute("timeout 30 openssl s_client -connect %s:443 &" % domain)
        #openssl_data = sp.execute("curl -I -k https://%s &" % domain)
        self.step.genInfo(openssl_data)
        time.sleep(5)

    def abortTraffic(self):
        """
        Abort all traffic
        """
        self.step.genStep("Aborting traffic")
        list(map(lambda x: x.execute("kill -9 `ps -ef | grep -e ping -e iperf -e openssl | grep -v color | awk '{print $2}'`"), [self.src_sess1, self.src_sess2]))
        self.step.genInfo("Traffic aborted")

    def setUpOptimizingSaaSServices(self, sps=None, enable=True, rtt_interval=360, ping_interface="wan1"):
        #Enable SaaS optimization enables the appliance to contact Ecorg's Unity Cloud Intelligence Service and download information about SaaS services.
        self.step.genStep('Enable SaaS optimization on both appliances.')
        if sps is None:
            sps = self.sps
        for sp in sps:
            allCloudRes = {}
            allCloudRes['rtt_interval'] = rtt_interval
            allCloudRes['ping_src_intf'] = ping_interface
            allCloudRes['enable'] = enable
            res = appliancePostBySp(RestURL.CLOUD_APPLICATIONS_CONFIG, allCloudRes, sp)
            self.step.genInfo(res)
        self.step.genInfo(allCloudRes)

    def decryptUseCaCertificate(self):
        self.step.genStep("on appliance,enable Decrypt-Use CA certificate.")
        data={"config": {"signing": {}, "cert-substitution": True, "builtin_signing": True}}
        appliancePostBySp(RestURL.SSLSUBSTITUTECERT, data, self.sp1)
        appliancePostBySp(RestURL.SSLSUBSTITUTECERT, data, self.sp2)

    def doNotDecryptSslTraffic(self):
        self.step.genStep("on appliance,do not decrypt ssl traffic")
        data={"config": {"signing": {}, "cert-substitution": False, "builtin_signing": True}}
        appliancePostBySp(RestURL.SSLSUBSTITUTECERT, data, self.sp1)
        appliancePostBySp(RestURL.SSLSUBSTITUTECERT, data, self.sp2)

    def decryptUserCaCertificateCustomCa(self):
        '''
        on spa and spb,enable decrypt-use ca certificate and custom ca certificate
        '''
        appliancePostBySp(RestURL.SSLSUBSTITUTECERT, self.ca_rsa_data, self.sp1)
        appliancePostBySp(RestURL.SSLSUBSTITUTECERT, self.ca_rsa_data, self.sp2)

    def changeSaasOptimizeAdvertiseOnAppliance(self, sps=None, client_enabled=True, advertise_value=True, rtt_threshold=10,
                                               appName=None):
        self.step.genStep("On appliance,change optimize,advertise and rtt_threshold")
        if sps is None:
            sps = self.sps
        if appName is None:
            appName = self.appName
        for sp in sps:
            allCloudRes = applianceGetBySp(RestURL.CLOUD_APPLICATIONS_CONFIG, sp)
            if allCloudRes.get('application'):
                for appNum in allCloudRes['application']:
                    if allCloudRes['application'][appNum]['app_name'] == appName:
                        if self.beyond9600:
                            json_data = {"num_pings": allCloudRes['num_pings'],
                                     "application": [{"domain": allCloudRes['application'][appNum]['domain'],
                                                      "self": allCloudRes['application'][appNum]['self'],
                                                      "ssl_enabled": allCloudRes['application'][appNum]['ssl_enabled'],
                                                      "enabled": advertise_value,
                                                      "app_name":appName,
                                                      "ports": "",
                                                      "client_enabled": client_enabled,
                                                      "rtt_threshold": rtt_threshold,
                                                      "user_modified": allCloudRes['application'][appNum]['user_modified']}],
                                     "rtt_interval": allCloudRes['rtt_interval'],
                                     "enable": True
                                     #,
                                     #"user_modifed": allCloudRes['user_modifed']
                                     }
                        else:
                            json_data = {"num_pings": allCloudRes['num_pings'],
                                         "application": [{"domain": allCloudRes['application'][appNum]['domain'],
                                                          "self": allCloudRes['application'][appNum]['self'],
                                                          "ssl_enabled": allCloudRes['application'][appNum][
                                                              'ssl_enabled'],
                                                          "enabled": advertise_value,
                                                          "app_name": appName,
                                                          "ports": "",
                                                          "client_enabled": client_enabled,
                                                          "rtt_threshold": rtt_threshold,
                                                          "user_modified": allCloudRes['application'][appNum][
                                                              'user_modified']}],
                                         "rtt_interval": allCloudRes['rtt_interval'],
                                         "enable": True
                                         # ,
                                         # "user_modifed": allCloudRes['user_modifed']
                                         }

                        res = appliancePostBySp(RestURL.CLOUD_APPLICATIONS_CONFIG, json_data, sp)
                        self.step.genInfo('Successfully applied SaaS optimize,advertise,rtt_threshold changes, SaaSAppName:%s' % appName)

    def configureNetworkRoleAndSite(self, sps=None, role=0):
        self.step.genStep("Configure network role for appliances")
        if sps is None:
            sps = self.sps
        for sp in sps:
            spid = self.getApplianceID(sp['name'])
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % spid, {"id": spid, "networkRole": role})

    def verify_routes(self, sp, subnet, learned=False, appname=None, state='UP', saasid=None, peername=None,
                      learnedfrom=None):
        flag1 = False
        for i in range(30):
            routes = applianceGetBySp(RestURL.SUBNETS3_ALL, sp)['subnets']
            for r in routes['entries']:
                if r['state']['prefix'] == subnet:
                    if learned:
                        if r['state']['learned']:
                            flag1 = True
                    else:
                        flag1 = True
            if flag1:
                break
            time.sleep(10)
        assert_true(flag1, "Route not found in routing table")
        flag = False
        for data in routes['entries']:
            route = data['state']
            if route['prefix'] == subnet:
                if learned:
                    if route['learned']:
                        if route['saasAppName'] == appname and route['state'] == state and str(route['saas']) == saasid \
                                and route['peername'] == peername and route['learnedFromIp'] == learnedfrom:
                            flag = True
                else:
                    if route['saasAppName'] == appname and route['state'] == state and str(route['saas']) == saasid:
                        flag = True
            if flag:
                self.step.genInfo("{} route found on {}".format(subnet, sp['name']))
                break
        assert_true(flag, "Route not found")

    def configure_router_id(self, sp, routerId):
        self.disable_ospf(sp)
        self.step.genInfo("Configure ospf router-id")
        sp.execute("ospf router-id {}".format(routerId))
        self.enable_ospf(sp)

    def enable_ospf(self, sp):
        self.step.genStep("Enable ospf")
        sp.execute("ospf enable")
    def disable_ospf(self, sp):
        self.step.genStep("Disable ospf")
        sp.execute("ospf disable")

    def check_saas_route(self, sp, ip):
        ospf_routes = sp.execute("show rtm rib")
        flag = False
        for line in ospf_routes.split("\n"):
            if ip in line:
                flag = True
        assert_false(flag, "{} route found".format(ip))

    def tunnel_setting_ipsec_udp(self):
        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        if manager_data['settings'] == {}:
            self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
            manager_data['enable'] = False
            manager_data['overwriteExistingTunnels'] = True
            manager_data['tunnelMode'] = "ipsec"
            manager_data['settings'] = {}
            setting = {
                "jitter": 0,
                "autoMtu": True,
                "dpdDelay": 300,
                "udpFlows": 256,
                "pfsgroup": "14",
                "lifetime": 360,
                "ipsecAntiReplayWindow": "1024",
                "udpDestinationPort": 4163,
                "ikeAuthenticationAlgorithm": "sha1",
                "dpdRetry": 5,
                "latency": 0,
                "selectedFastfail": 1,
                "autoMaxBandwidthEnabled": True,
                "authenticationAlgorithm": "sha1",
                "idStr": "",
                "dhgroup": "14",
                "fastfailWaitRtt": 5,
                "lossVal": 0,
                "dscp": "be",
                "selectedFec": "disable",
                "pfs": True,
                "ikeEncryptionAlgorithm": "default",
                "fecMinRatio": 0,
                "idType": "address",
                "lifebytes": 0,
                "admin": "up",
                "encryptionAlgorithm": "",
                "fecMaxRatio": 10,
                "mtu": 1600,
                "exchangeMode": "main",
                "mode": "ipsec_udp",
                "ikeLifetime": 360,
                "retryCount": 30,
                "fastfailWaitBase": 150,
                "reorderWait": 100
            }
            for i in range(1, 4):
                manager_data['settings'][str(i)] = setting
            ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
            manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['enable'] = True
        manager_data["overwriteExistingTunnels"] = True
        manager_data['settings']['1']['mode'] = "ipsec_udp"
        manager_data['settings']['2']['mode'] = "ipsec_udp"
        manager_data['settings']['3']['mode'] = "ipsec_udp"
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            self.after()
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            time.sleep(300)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
