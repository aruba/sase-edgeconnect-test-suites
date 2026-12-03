import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.appliancerestsession import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaTemp
from api.common.vrcli import *
import re
import ipaddress

class SystemVxoaMulticast2Temp(SystemVxoaTemp, FlowsHelpers):
    """
    This is a template for phase2 multicast testcases.
    author: lab_user
    """
    def init(self):
        pass

    def setUp(self):
        self.base_init()
        self.interfaces = {}
        self.labels = {}
        self.gms_rest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        logging.info(self.sps)

        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.vr_names = self.drive_data['vr_names']
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        self.tg_names = self.drive_data['tg_names']
        self.tgs = createSpecificTgInfos(self.tg_names, params_match_rule='full')

        logging.info('tgs is %s' % self.tgs)
        """
        self.tga1 = self.tgs[0]
        self.tga2 = self.tgs[1]
        self.tga3 = self.tgs[2]
        self.tgb1 = self.tgs[3]
        """
        self.BIO1 = self.drive_data["BIO"][0]
        #self.mcast_group = '<redacted-ip>'
        self.mcast_group = self.drive_data['mcast_group'][0]
        self.exp_tunnel_count = int(self.drive_data['exp_tunnel_count'][0])
        for sp in self.sps:
            self.interfaces[sp['name']] = self.drive_data['%s_dep_interfaces' % sp['name']]
            self.labels[sp['name']] = self.drive_data['%s_dep_labels' % sp['name']]
        self.zones = self.drive_data['dep_zones']
        self.fwmodes = self.drive_data['dep_fwmodes']
        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def address_group(self, name="", change="", includedIPs_list=[""], excludedIPs_list=[""], includedGroups_list=[""], comment=""):	
        if (change=="addition"):	
            url = GmsRestURL.ADDRESS_GROUP	
            data = {	
                      "name": name,	
                      "type": "AG",	
                      "rules": [	
                        {	
                          "includedIPs": includedIPs_list,	
                          "excludedIPs": excludedIPs_list,	
                          "includedGroups": includedGroups_list,	
                          "comment": comment	
                        }	
                      ]	
                   }	
            self.step.genInfo("Data:%s" % data)	
            postGmsRestSession(url, data)	
            self.step.genInfo("Address_group %s configured" % name)
            time.sleep(15)

        elif (change=="modify"):	
            url = GmsRestURL.ADDRESS_GROUP_NAME	
            data = getGmsRestSession(url % name)	
            self.step.genInfo("Current Address-group config is:%s" % data)	
            for item in includedIPs_list:	
                self.step.genInfo("Item:%s" % item)	
                data['rules'][0]['includedIPs'].append(item)	
            for item in excludedIPs_list:	
                self.step.genInfo("Item:%s" % item)	
                data['rules'][0]['excludedIPs'].append(item)	
            for item in includedGroups_list:	
                self.step.genInfo("Item:%s" % item)	
                data['rules'][0]['includedGroups'].append(item)	
            self.step.genInfo("Address_group Modified as:%s" % data)	
            postGmsRestSession(GmsRestURL.ADDRESS_GROUP, data)
            time.sleep(15)
        elif (change == "delete"):	
            url = GmsRestURL.ADDRESS_GROUP_DELETE	
            deleteGmsRestSession(url % name)	
            self.step.genInfo("Address_group %s deleted" % name)
            time.sleep(15)
        else:	
            self.step.genInfo("No changes made in Address-group")

    def enable_multicast(self, sps=None, enable=True):
        url = RestURL.MULTICAST_ENABLE
        data = {"enable": enable}
        action = 'enable' if enable else 'disable'
        for sp in sps:
            appliancePostBySp(url, data, sp)
            self.step.genInfo("Multicast %sd on %s" % (action, sp['name']))
        time.sleep(15)

    def config_multicast(self, sp, rp, intf_list=None, filter_name=""):
        url = RestURL.MULTICAST_CONFIG
        data = applianceGetBySp(url, sp)
        logging.info(data)
        if "pim" not in data:
            data["pim"] = {}
        if "igmp" not in data:
            data["igmp"] = {}
        data["rp"] = rp
        for intf in intf_list:
            data["pim"][intf] = {"enable": True}
            data["igmp"][intf] = {"enable": True}
        if filter_name:	
            data["filter_name"] = filter_name
        appliancePostBySp(url, data, sp)
        time.sleep(15)

    def unconfig_multicast(self, sp, rp, intf_list=None, filter_name=""):
        url = RestURL.MULTICAST_CONFIG
        data = applianceGetBySp(url, sp)
        logging.info(data)
        if "pim" not in data:
            data["pim"] = {}
        if "igmp" not in data:
            data["igmp"] = {}
        data["rp"] = rp
        for intf in intf_list:
            data["pim"][intf] = {"enable": False}
            data["igmp"][intf] = {"enable": False}
        if filter_name:	
            data["filter_name"] = ""
        appliancePostBySp(url, data, sp)
        time.sleep(15)
        
    def multicast_group_filter(self, sp, filter_name=""):	
        url = RestURL.MULTICAST_CONFIG	
        data = applianceGetBySp(url, sp)	
        logging.info(data)	
        if filter_name:	
            data["filter_name"] = filter_name	
        else:	
            data["filter_name"] = ""	
        appliancePostBySp(url, data, sp)
        time.sleep(15)

    def mcast_grp_join(self, session, mcast_group=(lab_credentials.get('ip_3152')), timeout=10):
        session.execute('killall iperf')
        output = session.execute("iperf -s -u -B %s &" % mcast_group, timeout=timeout)
        self.step.genInfo(output)
        time.sleep(30)

    def mcast_grp_leave(self, session):
        """
        output = session.execute('\003')
        self.step.genInfo(output)
        time.sleep(0.1)
        output = session.execute('\003')
        self.step.genInfo(output)
        """
        logging.info("Execute following command on %s" % session.session['name'])
        logging.info("kill -9 `ps -ef | grep -e \"iperf -s.*%s\" | grep -v color | awk '{print $2}'`" % self.mcast_group)
        output = session.execute("kill -9 `ps -ef | grep -e \"iperf -s.*%s\" | grep -v color | awk '{print $2}'`" % self.mcast_group)
        logging.info(output)
        time.sleep(15)

    def verify_mcast_routes(self, sp, route_list, status="presence", iterations=30, interval=10):
        if status == "presence":
            self.step.genInfo("Expected routes: %s" % route_list)
        else:
            self.step.genInfo("Not expected routes: %s" % route_list)
        url = RestURL.MULTICAST_ROUTES
        for iter in range(iterations):
            logging.info("Iteration:%s/%s, Interval:%s seconds" % ((iter + 1), iterations, interval))
            output = applianceGetBySp(url, sp)
            self.step.genInfo("Found routes: %s" % output)
            all_found = 1
            not_found_list = []
            for i in range(len(route_list)):
                found = 0
                for j in range(len(output)):
                    if route_list[i]['source'] == output[j]['source'] and \
                        route_list[i]['group'] == output[j]['group']:
                        # route entry found, verify inIntf and outIntfList
                        inintf_status = 1
                        outintf_status = 1
                        logging.info("===============================")
                        logging.info("source: %s, group: %s" % (route_list[i]['source'], route_list[i]['group']))
                        logging.info("inintf exp %s, inintf actual %s" % (route_list[i]['inIntf'], output[j]['inIntf']))
                        logging.info("outintf exp %s, outintf actual %s" % (route_list[i]['outIntfList'], output[j]['outIntfList']))
                        if route_list[i]['inIntf'] != output[j]['inIntf']:
                            inintf_status = 0
                        if route_list[i]['outIntfList'] != output[j]['outIntfList']:
                            outintf_status = 0
                        logging.info("in status %s, out status %s" % (inintf_status, outintf_status))
                        logging.info("===============================")
                        if inintf_status and outintf_status:
                            found = 1
                            break
                if not found:
                    not_found_list.append(route_list[i])
                    all_found = 0
                elif status == "absence":
                    break
            if status == "presence" and all_found:
                break
            if status == "absence" and not found:
                break
            time.sleep(interval)
        if status == "presence":
            assert_true(all_found, "Not found routes: %s" % not_found_list)
        if status == "absence":
            assert_false(found, "Found route: %s" % route_list[i])

    def send_mcast_traffic(self, session, mcast_group=(lab_credentials.get('ip_3152')), timeout=10):
        self.step.genInfo('Starting multicast traffic to group %s.' % mcast_group)
        output = session.execute("iperf -c %s -b 0.01m -u -l 100 --num 10000000 -T 50 &" % mcast_group, timeout=timeout)
        self.step.genInfo(output)
        time.sleep(8)

    def parse_sh_piml_adj(selfself, spsession):
        count = 0
        line_num = 0
        output = spsession.execute('show pimlite adjacency')
        for line in output.splitlines():
            if re.search("\(.*\)", line):
                entry_found = 1
                line_num += 1
                entries[count].append(line)
            if entry_found and line_num < 4:
                entries[count].append(line)
                line_num += 1
            if line_num == 4:
                entry_found = 0
                count += 1
        logging.info(entries)

    def configure_vr(self, vrsession, cmds):
        for cmd in cmds:
            vrsession.execute(cmd)
        time.sleep(40)

    def disable_enable_mcast(self, sps):
        sp_list = [x['name'] for x in sps]
        self.step.genInfo("Disabling multicast on appliances %s" % sp_list)
        self.enable_multicast(sps=sps, enable=False)
        time.sleep(10)
        self.enable_multicast(sps=sps, enable=True)
        time.sleep(10)

    def parse_sh_pim_internal_stats(self, spsession):
        ret = {}
        output = spsession.execute("show pim internal stats")
        ret['num_sent_crp_advert'] = re.search(r'num_sent_crp_advert ([0-9]+)', output).group(1)
        ret['num_sent_register'] = re.search(r'num_sent_register ([0-9]+)', output).group(1)
        ret['num_sent_register_stop'] = re.search(r'num_sent_register_stop ([0-9]+)', output).group(1)
        ret['num_recv_crp_advert'] = re.search(r'num_recv_crp_advert ([0-9]+)', output).group(1)
        ret['num_recv_register'] = re.search(r'num_recv_register ([0-9]+)', output).group(1)
        ret['num_recv_register_stop'] = re.search(r'num_recv_register_stop ([0-9]+)', output).group(1)
        ret['num_err_crp_advert'] = re.search(r'num_err_crp_advert ([0-9]+)', output).group(1)
        ret['num_err_register'] = re.search(r'num_err_register ([0-9]+)', output).group(1)
        ret['num_err_register_stop'] = re.search(r'num_err_register_stop ([0-9]+)', output).group(1)
        ret['num_recv_ignored_type'] = re.search(r'num_recv_ignored_type ([0-9]+)', output).group(1)
        ret['num_recv_unknown_ver'] = re.search(r'num_recv_unknown_ver ([0-9]+)', output).group(1)
        ret['num_recv_bad_checksum'] = re.search(r'num_recv_bad_checksum ([0-9]+)', output).group(1)
        ret['num_recv_bad_length'] = re.search(r'num_recv_bad_length ([0-9]+)', output).group(1)
        ret['num_crp_advert_filtered'] = re.search(r'num_crp_advert_filtered ([0-9]+)', output).group(1)
        return ret

    def add_sub_interface(self,spa, iface, ip, vlan=None, update_dep={}):
        self.step.genStep("Add sub interface")
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                dep_ifaces["applianceIPs"].append(dep_ifaces["applianceIPs"][0].copy())
                logging.info("ip.............%s......%s"%(ip,dep_ifaces["applianceIPs"][-1]["ip"]))
                dep_ifaces["applianceIPs"][-1]["ip"] = ip
                if vlan:
                    dep_ifaces["applianceIPs"][-1]["vlan"] = vlan
                logging.info("Deployment data to post %s"% dep_data)
                appliancePostBySp(RestURL.DEPLOYMENT,dep_data, spa)
                logging.info("Added sub iface %s with ip %s" % (iface,ip))
                if update_dep:
                    update_dep['phy_interface'] = iface
                    self.update_deployment_profile(spa, sub_int_update=True, sub_interfaces=[update_dep])
                    logging.info("Updated Deployment for sub iface %s with ip %s" % (iface, ip))
                break
        else:
            logging.warning("Unable to find the interface %s"%iface)
        time.sleep(15)

    def create_static_route(self, sp, vrf="Default", subnet="", nhop=("0.0.0.0"), interface="default", metric="50",
                            dir="ANY", gms_marked=False, comment=None, via_cli=False):
        if comment is None:
            comment = "\"\""
        self.step.genInfo("Configure static route for prefix %s in vrf %s on appliance %s with nexthop=%s, interface=%s, "
                          "metric=%s, dir=%s, comment=%s"% (subnet, vrf, sp['name'], nhop, interface, metric, dir, comment))

        if not via_cli:
            if vrf != "None":
                vrf_id = self.get_segment_id(segment=vrf)
                rest_url = RestURL.SUBNETS3_CONFIGURED + "/vrfs/" + str(vrf_id)
            else:
                rest_url = RestURL.SUBNETS3_CONFIGURED
            logging.info(rest_url)
            existing_configured_subnets = applianceGetBySp(rest_url, sp)
            import pprint
            pprint.pprint(existing_configured_subnets)
            if "prefix" not in existing_configured_subnets:
                existing_configured_subnets = {}
                existing_configured_subnets["prefix"] = {}
            json_data = {
                subnet: {
                    "nhop": {
                        nhop: {
                            "interface": {
                                interface: {
                                    "comment": comment,
                                    "metric": metric,
                                    "dir": dir,
                                    "gms_marked": gms_marked
                                }
                            }
                        }
                    }
                }
            }
            existing_configured_subnets['prefix'].update(json_data)
            json_data = existing_configured_subnets
            #rest_url = RestURL.SUBNETS3_CONFIGURED + "/vrfs/" + str(vrf_id)
            appliancePostBySp(rest_url, json_data, sp)
        else:
            for i in range(len(self.spsessions)):
                if self.spsessions[i].hostname == sp['name']:
                    spsession = self.spsessions[i]
                    break
            if vrf != "None":
                seg_str = "segment %s" % vrf
            else:
                seg_str = ""
            spsession.execute("subnet %s %s nexthop %s interface %s metric %s"
                                                % (subnet, seg_str, nhop, interface, metric))
            spsession.execute("subnet %s %s nexthop %s interface %s comment %s"
                                        % (subnet, seg_str, nhop, interface, comment))
            spsession.execute("subnet %s %s nexthop %s interface %s dir %s"
                                        % (subnet, seg_str, nhop, interface, dir))
        time.sleep(15)

    def derive_nw_from_ip_mask(self, ip, mask):
        intf = ipaddress.IPv4Interface("%s/%s" % (ip, mask))
        return str(intf.network)

    def configVR(self, vrsess, cmd_list=""):
        list(map(lambda x: vrsess.execute(x), cmd_list))
        time.sleep(40)

    def configVRDisablePaging(self, vrsess):
        vrsess.execute("terminal length 0")
        time.sleep(15)

    def delete_static_routes(self, sp, vrf="None"):
        json_data = {}
        if vrf == "None":
            rest_url = RestURL.SUBNETS3_CONFIGURED
        else:
            vrf_id = self.get_segment_id(segment=vrf)
            rest_url = RestURL.SUBNETS3_CONFIGURED + "/vrfs/" + str(vrf_id)
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, sp)
        time.sleep(15)

    def get_intf_ip_mask(self, sp, intf):
        rest_url = RestURL.NETWORK_INTERFACES
        rest_output = applianceGetBySp(rest_url, sp)
        for i in range(len(rest_output['ifInfo'])):
            if rest_output['ifInfo'][i]['ifname'] == intf:
                ip = rest_output['ifInfo'][i]['ipv4']
                mask = rest_output['ifInfo'][i]['ipv4mask']
                return ip, mask



