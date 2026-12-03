import lab_credentials
import time,logging,re,hashlib,ipaddress
from api.common.appliancecli import *
from api.common.appliancerestsession import *
from api.common.vrcli import *
import random


class BGPCli(object):
    """
    Used to config/get BGP info from appliance CLI.
    """
    def __init__(self, sps, spsessions):
        self.sps = sps
        self.sp_sessions = spsessions
        # Identify route type according to show subnet output
        # For local EBGP or IBGP, peer ip is neighbor ip, e.g: LRN_BGP/EBGP,<redacted-ip> ADV,ADV_OSPF,ADV_BGP
        # We can use peer ip to identify peer type;
        # For remote EBGP or IBGP, peer ip is tunnel ip, e.g: LRN_SPS,<redacted-ip>,LRN_BGP/EBGP ADV_OSPF,ADV_BGP
        # We will use getSpecificRouteOriginallyPeer() to identify specific route originally peer ip by tunnel ip;
        # And then we can use peer ip to identify peer type;
        self.bgp_peers_type = {
            # '<redacted-ip>': 'BR'
            # '<redacted-ip>': 'TR',
            # '<redacted-ip>': 'PE',
            # '<redacted-ip>': 'BR'
            # '<redacted-ip>': 'TR'
        }
        self.sp_learned_route_original_source = {
            # '<redacted-ip>_<redacted-ip>/32': '<redacted-ip>',
            # '<redacted-ip>_<redacted-ip>/32': '<redacted-ip>'
        }
        self.exp_subnet_learned = []
        self.sp_vxoa_821 = 0

    def getBGPInfo(self, sp_session, opt='summary'):
        # MUST run a 'sh bgp summary' before 'sh bgp neighbors', otherwise will return nothing
        if opt == 'neighbors':
            sp_session.execute("no cli session paging enable", timeout=60)
            sp_session.execute("sh bgp summary", timeout=60)
        bgp_info = sp_session.execute("sh bgp %s" % opt, timeout=60)
        return bgp_info

    def getBGPState(self, sp_session):
        bgp_summary = self.getBGPInfo(sp_session)
        bgp_state = re.findall(r'BGP Activation status:\s+(.*)', bgp_summary, re.M)[0].strip()
        return bgp_state

    def configSubnetSharedOutboundRouteMap821x(self, sp_sessions):
        for sess in sp_sessions:
            is_821x = compareApplianceVersion(sess, (lab_credentials.get('ip_0368')))
            if is_821x:
                logging.info("Setup 'Redistribute routes to SD-WAN Fabric'")
                # By CLI with custom_rtmap_to_subsh
                int_cli = "/cn/routing/rtmap/config/map/custom_rtmap_to_subsh/map_type value string subshare-out"
                sess.execute('internal set modify - %s' % int_cli, timeout=60)
                sess.execute('rtmap custom_rtmap_to_subsh 10 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 10 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local')
                sess.execute('rtmap custom_rtmap_to_subsh 10 set setstr action:permit')
                sess.execute('rtmap custom_rtmap_to_subsh 20 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 20 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp')
                sess.execute('rtmap custom_rtmap_to_subsh 20 set setstr action:permit')
                sess.execute('rtmap custom_rtmap_to_subsh 30 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 30 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf')
                sess.execute('rtmap custom_rtmap_to_subsh 30 set setstr action:permit')
                sess.execute('system auto-subnet route-map custom_rtmap_to_subsh outbound', timeout=60)
                sess.execute('wr m', timeout=60)

    def configBGP(self, sp_idx, sp_session, bgp_config, bgp_nbr=[], bgp_phase=0):
        """
        params:
            spsession: appliance session
            bgp_config: ['enable', 100, '<redacted-ip>', 'enable']
        cmd:
            bgp enable
            bgp asn 100
            bgp router-id <redacted-ip>
            system auto-subnet bgp-redistribute enable
        """
        logging.info("Remove exist BGP Peers")
        self.removeBGPPeers(sp_session)
        logging.info("Disable BGP")
        sp_session.execute("bgp disable")
        time.sleep(5)
        logging.info("Config BGP with new configuration: %s" % bgp_config)
        # Autonomous System Number
        sp_session.execute("bgp asn %s" % bgp_config[1])
        # Router ID
        sp_session.execute("bgp router-id %s" % bgp_config[2])
        # BGP Peers
        if len(bgp_nbr) > 0:
            self.configBGPPeer(sp_idx, sp_session, bgp_nbr, bgp_phase)
        # Redistribute BGP routes to Ecorg peers
        is_821x = compareApplianceVersion(sp_session, (lab_credentials.get('ip_0368')))
        if is_821x:
            adv_bgp_flag = 'permit' if bgp_config[3] == 'enable' else 'deny'
            int_cli = "/cn/routing/rtmap/config/map/custom_rtmap_to_subsh/map_type value string subshare-out"
            sp_session.execute('internal set modify - %s' % int_cli)
            sp_session.execute('rtmap custom_rtmap_to_subsh 10 comment ""')
            sp_session.execute('rtmap custom_rtmap_to_subsh 10 enable')
            sp_session.execute('rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local')
            sp_session.execute('rtmap custom_rtmap_to_subsh 10 set setstr action:permit')
            sp_session.execute('rtmap custom_rtmap_to_subsh 20 comment ""')
            sp_session.execute('rtmap custom_rtmap_to_subsh 20 enable')
            sp_session.execute('rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp')
            sp_session.execute('rtmap custom_rtmap_to_subsh 20 set setstr action:%s' % adv_bgp_flag)
            sp_session.execute('rtmap custom_rtmap_to_subsh 30 comment ""')
            sp_session.execute('rtmap custom_rtmap_to_subsh 30 enable')
            sp_session.execute('rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf')
            sp_session.execute('rtmap custom_rtmap_to_subsh 30 set setstr action:permit')
            sp_session.execute('system auto-subnet route-map custom_rtmap_to_subsh outbound')
        else:
            sp_session.execute("system auto-subnet bgp-redistribute %s" % bgp_config[3])
        # Redistribute OSPF routes to BGP
        logging.info("bgp_config: %s" % bgp_config)
        if bgp_phase >= 1:
            if len(bgp_config) >= 5:
                if is_821x:
                    adv_ospf_to_bgp = 'deny' if bgp_config[4] == 'disable' else 'permit'
                    rtmap_bgp_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[sp_idx])
                    for key in rtmap_bgp_out:
                        for pri in rtmap_bgp_out[str(key)]['prio']:
                            if rtmap_bgp_out[str(key)]['prio'][str(pri)]['match']['src_proto'] == 'ospf':
                                if len(bgp_config) >= 6:
                                    if int(bgp_config[5]) >= 1:
                                        rtmap_bgp_out[str(key)]['prio'][str(pri)]['match']['ospf_tag'] = bgp_config[5]
                                rtmap_bgp_out[str(key)]['prio'][str(pri)]['set']['action'] = adv_ospf_to_bgp
                    logging.info("rtmap_bgp_out: %s" % rtmap_bgp_out)
                    ret_bgp = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_bgp_out, self.sps[sp_idx])
                    logging.info("ret_bgp: %s" % ret_bgp)
                else:
                    sp_session.execute("%s bgp redistribute ospf" % 'no' if bgp_config[4] == 'disable' else '')
                    if len(bgp_config) >= 6:
                        # Filter Tag
                        sp_session.execute("bgp redistribute ospf filter %s" % bgp_config[5])
        # Enable BGP
        sp_session.execute("bgp %s" % bgp_config[0])
        sp_session.execute("wr m")

    def configBGP821x(self, sp_idx, sp_session, bgp_config, bgp_nbr=[], bgp_phase=3):
        """
        params:
            sp_idx: sps index
            sp_session: appliance session
            bgp_config: [EnableBGP, ASN, RouterID, GracefulRestart, MaxRestartTime, StalePathTime, ASPathPropagate]
        cmd:
            bgp as-path-advertise enable
            bgp asn 100
            bgp enable
            bgp graceful-restart enable
            bgp graceful-restart max-restart-time 200
            bgp graceful-restart stale-path-time 500
            bgp neighbor <redacted-ip> export-map 4294967295
            bgp neighbor <redacted-ip> local-interface wan1
            bgp neighbor <redacted-ip> next-hop-self enable
            bgp neighbor <redacted-ip> remote-as 102
            bgp neighbor <redacted-ip> route-map bgp_102_in inbound
            bgp neighbor <redacted-ip> route-map bgp_102_out outbound
            bgp router-id <redacted-ip>

        """
        logging.info("Remove exist BGP Peers")
        self.removeBGPPeers(sp_session)
        ospf_status = self.getOSPFStatus(sp_session)
        logging.info("Disable BGP and OSPF")
        sp_session.execute("bgp disable")
        sp_session.execute("ospf disable")
        time.sleep(10)
        logging.info("Config BGP with new configuration: %s" % bgp_config)
        sp_session.execute("bgp asn %s" % bgp_config[1])
        sp_session.execute("bgp router-id %s" % bgp_config[2])
        if bgp_config[3] == 'enable':
            cmd_gr = "bgp graceful-restart enable"
        else:
            cmd_gr = "no bgp graceful-restart enable"
        sp_session.execute(cmd_gr)
        sp_session.execute("bgp graceful-restart max-restart-time %s" % bgp_config[4])
        sp_session.execute("bgp graceful-restart stale-path-time %s" % bgp_config[5])
        sp_session.execute("bgp as-path-advertise %s" % bgp_config[6])
        # config BGP peers
        if len(bgp_nbr) > 0:
            self.configBGPPeer821x(sp_idx, sp_session, bgp_nbr, bgp_phase)
        # run cli 'bgp enable' only after configured the bgp router-id
        sp_session.execute("bgp %s" % bgp_config[0])
        sp_session.execute("ospf %s" % ospf_status)
        sp_session.execute("wr m")

    def configBGPPeer821x(self, sp_idx, sp_session, bgp_nbr, bgp_phase=3):
        """
        params:
            sp_idx: sps index
            sp_session: appliance session
            bgp_nbr: [ip, interface, asn, status, next-hop-self, inbound-map, outbound-map, ka, hold, pwd, type]
        cmd:
            bgp as-path-advertise enable
            bgp asn 100
            bgp enable
            bgp graceful-restart enable
            bgp graceful-restart max-restart-time 200
            bgp graceful-restart stale-path-time 500
            bgp neighbor <redacted-ip> export-map 4294967295
            bgp neighbor <redacted-ip> local-interface wan1
            bgp neighbor <redacted-ip> next-hop-self enable
            bgp neighbor <redacted-ip> remote-as 102
            bgp neighbor <redacted-ip> route-map bgp_102_in inbound
            bgp neighbor <redacted-ip> route-map bgp_102_out outbound
            bgp router-id <redacted-ip>
        """
        for i, nbr in enumerate(bgp_nbr):
            logging.info("Config BGP Peer: %s" % nbr)
            sp_session.execute("bgp neighbor %s enable" % nbr[0])
            sp_session.execute("bgp neighbor %s local-interface %s" % (nbr[0], nbr[1]))
            sp_session.execute("bgp neighbor %s remote-as %s" % (nbr[0], nbr[2]))
            sp_session.execute("bgp neighbor %s %s" % (nbr[0], nbr[3]))
            sp_session.execute("bgp neighbor %s next-hop-self %s" % (nbr[0], nbr[4]))
            sp_session.execute("bgp neighbor %s route-map %s inbound" % (nbr[0], nbr[5]))
            sp_session.execute("bgp neighbor %s route-map %s outbound" % (nbr[0], nbr[6]))
            sp_session.execute("bgp neighbor %s ka %s" % (nbr[0], nbr[7]))
            sp_session.execute("bgp neighbor %s hold %s" % (nbr[0], nbr[8]))
            if nbr[9] == '':
                sp_session.execute("no bgp neighbor %s password" % nbr[0])
            else:
                sp_session.execute("bgp neighbor %s password %s" % (nbr[0], nbr[9]))

    def configBGPInboundRouteMap(self, sp_idx, rtmap_bgp_in):
        rtmap_inbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sps[sp_idx])
        logging.info("rtmap_inbound(get): %s" % rtmap_inbound)
        for key in rtmap_bgp_in:
            rtmap_inbound[str(key)] = {}
            rtmap_inbound[str(key)] = rtmap_bgp_in[str(key)]
        logging.info("rtmap_inbound(post): %s" % rtmap_inbound)
        ret_bgp_in = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, rtmap_inbound, self.sps[sp_idx])
        logging.info("ret_bgp_in: %s" % ret_bgp_in)
        time.sleep(5)

    def configBGPOutboundRouteMap(self, sp_idx, rtmap_bgp_out):
        rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[sp_idx])
        logging.info("rtmap_outbound(get): %s" % rtmap_outbound)
        for key in rtmap_bgp_out:
            rtmap_outbound[str(key)] = {}
            rtmap_outbound[str(key)] = rtmap_bgp_out[str(key)]
        logging.info("rtmap_outbound(post): %s" % rtmap_outbound)
        ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[sp_idx])
        logging.info("ret_bgp_out: %s" % ret_bgp_out)
        time.sleep(5)

    def getBGPRelatedCLIKeywords(self, sp_session, cmd_key):
        logging.info(("[31891] BGP-related CLI keywords have been changed to lower-case on trunk and " + lab_credentials.get('ip_0331') + "+"))
        bgp_cli_keywords = {
            'branch': ['Branch', 'branch'],
            'branch-transit': ['Branch-transit', 'branch-transit'],
            'pe-router': ['PE-router', 'pe-router'],
            'med': ['MED', 'med']
        }
        beyond_8171 = compareApplianceVersion(sp_session, (lab_credentials.get('ip_0331')))
        if beyond_8171:
            cmd_ret = bgp_cli_keywords[str(cmd_key).lower().strip()][1]
        else:
            cmd_ret = bgp_cli_keywords[str(cmd_key).lower().strip()][0]
        logging.info("cmd_key: %s, cmd_ret: %s" % (cmd_key, cmd_ret))
        return cmd_ret

    def removeBGPPeers(self, sp_session, nbr_ips=[]):
        """
        [admin@DC-ECV root]# sc show run | grep "bgp neighbor" | grep "remote-as"
            bgp neighbor <redacted-ip> remote-as 100 branch
            bgp neighbor <redacted-ip> remote-as 102 pe-router
            bgp neighbor <redacted-ip> remote-as 100 branch-transit
        """
        if len(nbr_ips) == 0:
            #nbr_list = self.getBGPPeers(sp_session, ret_format='nbr_table')
            #nbr_ips = map(lambda x: x[1], nbr_list)
            applianceCliToShell(sp_session)
            bgp_output = sp_session.execute('sc sh run | grep "remote-as"', timeout=60)
            logging.info("Configured BGP peer\n{}".format(bgp_output))
            applianceShellToCli(sp_session)
            if 'neighbor' not in bgp_output:
                return []
            nbr_list = bgp_output.splitlines()
            nbr_ips = [re.search('neighbor[ ]+([^ ]+)[ ]+remote-as', x).group(1) for x in nbr_list]
        logging.info("nbr_ips: %s" % nbr_ips)
        list(map(lambda x: sp_session.execute('no bgp neighbor ' + x), nbr_ips))
        return nbr_ips

    def configBGPPeer(self, sp_idx, sp_session, bgp_nbr, bgp_phase=0):
        """
        # export route map show with hex value, but set with int, 0 for all unchecked, 4294967295 for all checked.
        params:
            sp_session: appliance session
            bgp_nbr: bgp peers config
            bgp_phase: default is 0
                0: BGP-Phase1 for VXOA <= 8.1.5
                [peer_ip, peer_asn, enable_import, metric, peer_type, export_map, pwd]

                1: BGP-Phase2 for VXOA >= 8.1.6 and trunk
                [peer_ip, peer_asn, enable_import, med, peer_type, export_map, pwd,
                 admin_status, local_pref, as_prepend_cnt, ka, hold]

                2: BGP-Phase3 for VXOA >= 8.1.7 and trunk
                [peer_ip, peer_asn, enable_import, med, peer_type, export_map, pwd,
                admin_status, local_pref, as_prepend_cnt, ka, hold, input_med]
        """
        logging.info("Config BGP Peer with: %s" % bgp_nbr)
        # Introduce inbound/outbound route map since 8.2.1+
        is_821x = compareApplianceVersion(sp_session, (lab_credentials.get('ip_0368')))
        is_8303 = compareApplianceVersion(sp_session, (lab_credentials.get('ip_0372')))
        if is_821x:
            logging.info("Introduce inbound/outbound route map since 8.2.1+")
            self.sp_vxoa_821 = 1
            logging.info("self.sp_vxoa_821: %s" % self.sp_vxoa_821)
            for i, nbr in enumerate(bgp_nbr):
                sp_session.execute("bgp neighbor %s enable" % nbr[0])
                sp_session.execute("bgp neighbor %s remote-as %s" % (nbr[0], nbr[1]))
                if is_8303:
                    logging.info(("Add peer type Branch/PE-router back on " + lab_credentials.get('ip_0372') + "+"))
                    logging.info("PE-router learned routes will not be advertised to remote SP peers")
                    nbr_tp = 'PE-router' if 'router' in str(nbr[4]) else 'Branch'
                    sp_session.execute("bgp neighbor %s type %s" % (nbr[0], nbr_tp))
                if nbr[6] == '':
                    sp_session.execute("no bgp neighbor %s password" % nbr[0])
                else:
                    sp_session.execute("bgp neighbor %s password %s" % (nbr[0], nbr[6]))
                if bgp_phase >= 1:
                    sp_session.execute("bgp neighbor %s %s" % (nbr[0], nbr[7]))
                    sp_session.execute("bgp neighbor %s ka %s" % (nbr[0], nbr[10]))
                    sp_session.execute("bgp neighbor %s hold %s" % (nbr[0], nbr[11]))
                    if bgp_phase >= 2:
                        sp_session.execute("bgp neighbor %s next-hop-self enable" % nbr[0])
                self.convertAndSetPeerRouteMap(sp_idx, sp_session, nbr, bgp_phase)
        else:
            for i, nbr in enumerate(bgp_nbr):
                sp_session.execute("bgp neighbor %s enable" % nbr[0])
                if nbr[2] == 'disable':
                    sp_session.execute("bgp neighbor %s import-%s" % (nbr[0], nbr[2]))
                else:
                    sp_session.execute("no bgp neighbor %s import-disable" % nbr[0])
                remote_as_key = self.getBGPRelatedCLIKeywords(sp_session, nbr[4])
                sp_session.execute("bgp neighbor %s remote-as %s %s" % (nbr[0], nbr[1], remote_as_key))
                sp_session.execute("bgp neighbor %s export-map %s" % (nbr[0], nbr[5]))
                if nbr[6] == '':
                    sp_session.execute("no bgp neighbor %s password" % nbr[0])
                else:
                    sp_session.execute("bgp neighbor %s password %s" % (nbr[0], nbr[6]))
                if bgp_phase >= 1:
                    med_key = self.getBGPRelatedCLIKeywords(sp_session, 'med')
                    sp_session.execute("bgp neighbor %s %s %s" % (nbr[0], med_key, nbr[3]))
                    sp_session.execute("bgp neighbor %s %s" % (nbr[0], nbr[7]))
                    sp_session.execute("bgp neighbor %s local-preference %s" % (nbr[0], nbr[8]))
                    sp_session.execute("bgp neighbor %s as-prepend %s" % (nbr[0], nbr[9]))
                    sp_session.execute("bgp neighbor %s ka %s" % (nbr[0], nbr[10]))
                    sp_session.execute("bgp neighbor %s hold %s" % (nbr[0], nbr[11]))
                    if bgp_phase >= 2:
                        sp_session.execute("bgp neighbor %s inbound-med %s" % (nbr[0], nbr[12]))
                        sp_session.execute("bgp neighbor %s next-hop-self enable" % nbr[0])

    def convertAndSetPeerRouteMap(self, sp_idx, sp_session, nbr=[], bgp_phase=0):
        logging.info("Convert old export map[%s] to be inbound/outbound route map rules" % nbr[5])
        # sp_session.execute("bgp neighbor %s export-map %s" % (nbr[0], nbr[5]))
        # inbound/outbound route map
        rt_map_in = 'bgp_%s_in' % str(nbr[0]).replace('.', '')
        rt_map_out = 'bgp_%s_out' % str(nbr[0]).replace('.', '')
        # NO NEED TO remove old specific inbound/outbound route map and rules
        # sp_session.execute("no rtmap %s" % rt_map_in)
        # sp_session.execute("no rtmap %s" % rt_map_out)
        time.sleep(10)
        # add rtmap inbound and rules
        # use REST API to config route-map because the bug vxoa-50919
        rtmap_inbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sps[sp_idx])
        bgp_import_flag = 'deny' if nbr[2] == 'disable' else 'permit'
        rtmap_inbound[str(rt_map_in)] = {
            "map_type": "bgp-inbound",
            "prio": {
                "10": {
                    "gms_marked": False, "enabled": True, "comment": "",
                    "match": {
                        "bgp_med": str(nbr[12]), "src_proto": "bgp"
                    } if bgp_phase >= 2 else {"src_proto": "bgp"},
                    "set": {"action": bgp_import_flag}
                }
            }
        }
        logging.info("rtmap_inbound: %s" % rtmap_inbound)
        ret_bgp_in = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, rtmap_inbound, self.sps[sp_idx])
        logging.info("ret_bgp_in: %s" % ret_bgp_in)
        # add rtmap outbound and rules
        rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[sp_idx])
        rtmap_outbound[str(rt_map_out)] = {
            "map_type": "bgp-outbound",
            "prio": {}
        }
        if int(nbr[5]) == 0:
            for num, rule_proto in enumerate(['local', 'subshare', 'bgp', 'ospf', 'ss-bgp', 'ss-ospf']):
                rule_pri = (num + 1) * 10
                rtmap_outbound[str(rt_map_out)]["prio"][str(rule_pri)] = {
                    "gms_marked": False, "enabled": True, "comment": "",
                    "match": {"src_proto": str(rule_proto)},
                    "set": {"action": "deny"}
                }
        else:
            permit_proto_list = self.getPermitProtoByExportMap(nbr[4], nbr[5])
            for num, rule_proto in enumerate(permit_proto_list):
                rule_pri = (num + 1) * 10
                rtmap_outbound[str(rt_map_out)]["prio"][str(rule_pri)] = {
                    "gms_marked": False, "enabled": True, "comment": "",
                    "match": {"src_proto": str(rule_proto)},
                    "set": {
                        "bgp_lcl_pref": str(nbr[8]),
                        "bgp_med": str(nbr[3]),
                        "bgp_asn_prepend_cnt": str(nbr[9]),
                        "action": "permit"
                    } if bgp_phase >= 1 else {"action": "permit"}
                }
        logging.info("rtmap_outbound: %s" % rtmap_outbound)
        ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[sp_idx])
        logging.info("ret_bgp_out: %s" % ret_bgp_out)
        time.sleep(5)
        # config bgp peer inbound/outbound route map
        sp_session.execute("bgp neighbor %s route-map %s inbound" % (nbr[0], rt_map_in))
        sp_session.execute("bgp neighbor %s route-map %s outbound" % (nbr[0], rt_map_out))

    def getPermitProtoByExportMap(self, nbr_type, export_map=4294967295):
        exp_map_list = {
            "1": ['local'],
            "2": ['subshare'],
            "3": ['local', 'subshare'],
            "4": ['bgp'],
            "5": ['local', 'bgp'],
            "6": ['subshare', 'bgp'],
            "7": ['local', 'subshare', 'bgp'],
            "8": ['bgp'],
            "9": ['local', 'bgp'],
            "10": ['subshare', 'bgp'],
            "11": ['local', 'subshare', 'bgp'],
            "12": ['bgp'],
            "13": ['local', 'bgp'],
            "14": ['subshare', 'bgp'],
            "15": ['local', 'subshare', 'bgp'],
            "16": ['bgp'],
            "17": ['local', 'bgp'],
            "18": ['subshare', 'bgp'],
            "19": ['local', 'subshare', 'bgp'],
            "20": ['bgp'],
            "21": ['local', 'bgp'],
            "22": ['subshare', 'bgp'],
            "23": ['local', 'subshare', 'bgp'],
            "24": ['bgp'],
            "25": ['local', 'bgp'],
            "26": ['subshare', 'bgp'],
            "27": ['local', 'subshare', 'bgp'],
            "28": ['bgp'],
            "29": ['local', 'bgp'],
            "30": ['subshare', 'bgp'],
            "31": ['local', 'subshare', 'bgp'],
            "32": ['ss-bgp'],
            "33": ['local', 'ss-bgp'],
            "34": ['subshare', 'ss-bgp'],
            "35": ['local', 'subshare', 'ss-bgp'],
            "36": ['bgp', 'ss-bgp'],
            "37": ['local', 'bgp', 'ss-bgp'],
            "38": ['subshare', 'bgp', 'ss-bgp'],
            "39": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "40": ['bgp', 'ss-bgp'],
            "41": ['local', 'bgp', 'ss-bgp'],
            "42": ['subshare', 'bgp', 'ss-bgp'],
            "43": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "44": ['bgp', 'ss-bgp'],
            "45": ['local', 'bgp', 'ss-bgp'],
            "46": ['subshare', 'bgp', 'ss-bgp'],
            "47": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "48": ['bgp', 'ss-bgp'],
            "49": ['local', 'bgp', 'ss-bgp'],
            "50": ['subshare', 'bgp', 'ss-bgp'],
            "51": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "52": ['bgp', 'ss-bgp'],
            "53": ['local', 'bgp', 'ss-bgp'],
            "54": ['subshare', 'bgp', 'ss-bgp'],
            "55": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "56": ['bgp', 'ss-bgp'],
            "57": ['local', 'bgp', 'ss-bgp'],
            "58": ['subshare', 'bgp', 'ss-bgp'],
            "59": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "60": ['bgp', 'ss-bgp'],
            "61": ['local', 'bgp', 'ss-bgp'],
            "62": ['subshare', 'bgp', 'ss-bgp'],
            "63": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "64": ['ss-bgp'],
            "65": ['local', 'ss-bgp'],
            "66": ['subshare', 'ss-bgp'],
            "67": ['local', 'subshare', 'ss-bgp'],
            "68": ['bgp', 'ss-bgp'],
            "69": ['local', 'bgp', 'ss-bgp'],
            "70": ['subshare', 'bgp', 'ss-bgp'],
            "71": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "72": ['bgp', 'ss-bgp'],
            "73": ['local', 'bgp', 'ss-bgp'],
            "74": ['subshare', 'bgp', 'ss-bgp'],
            "75": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "76": ['bgp', 'ss-bgp'],
            "77": ['local', 'bgp', 'ss-bgp'],
            "78": ['subshare', 'bgp', 'ss-bgp'],
            "79": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "80": ['bgp', 'ss-bgp'],
            "81": ['local', 'bgp', 'ss-bgp'],
            "82": ['subshare', 'bgp', 'ss-bgp'],
            "83": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "84": ['bgp', 'ss-bgp'],
            "85": ['local', 'bgp', 'ss-bgp'],
            "86": ['subshare', 'bgp', 'ss-bgp'],
            "87": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "88": ['bgp', 'ss-bgp'],
            "89": ['local', 'bgp', 'ss-bgp'],
            "90": ['subshare', 'bgp', 'ss-bgp'],
            "91": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "92": ['bgp', 'ss-bgp'],
            "93": ['local', 'bgp', 'ss-bgp'],
            "94": ['subshare', 'bgp', 'ss-bgp'],
            "95": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "96": ['ss-bgp'],
            "97": ['local', 'ss-bgp'],
            "98": ['subshare', 'ss-bgp'],
            "99": ['local', 'subshare', 'ss-bgp'],
            "100": ['bgp', 'ss-bgp'],
            "101": ['local', 'bgp', 'ss-bgp'],
            "102": ['subshare', 'bgp', 'ss-bgp'],
            "103": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "104": ['bgp', 'ss-bgp'],
            "105": ['local', 'bgp', 'ss-bgp'],
            "106": ['subshare', 'bgp', 'ss-bgp'],
            "107": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "108": ['bgp', 'ss-bgp'],
            "109": ['local', 'bgp', 'ss-bgp'],
            "110": ['subshare', 'bgp', 'ss-bgp'],
            "111": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "112": ['bgp', 'ss-bgp'],
            "113": ['local', 'bgp', 'ss-bgp'],
            "114": ['subshare', 'bgp', 'ss-bgp'],
            "115": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "116": ['bgp', 'ss-bgp'],
            "117": ['local', 'bgp', 'ss-bgp'],
            "118": ['subshare', 'bgp', 'ss-bgp'],
            "119": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "120": ['bgp', 'ss-bgp'],
            "121": ['local', 'bgp', 'ss-bgp'],
            "122": ['subshare', 'bgp', 'ss-bgp'],
            "123": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "124": ['bgp', 'ss-bgp'],
            "125": ['local', 'bgp', 'ss-bgp'],
            "126": ['subshare', 'bgp', 'ss-bgp'],
            "127": ['local', 'subshare', 'bgp', 'ss-bgp'],
            "141": ['local', 'bgp', 'ospf'],
            "431": ['local', 'subshare', 'bgp', 'ospf', 'ss-bgp', 'ss-ospf'],
            "511": ['local', 'subshare', 'bgp', 'ospf', 'ss-bgp', 'ss-ospf'],
            "4294967295": ['local', 'subshare', 'bgp', 'ospf', 'ss-bgp', 'ss-ospf']
        }
        if str(export_map) not in exp_map_list:
            export_map == 4294967295
        if export_map == 4294967295:
            if nbr_type.lower() == 'branch':
                permit_proto_list = ['local', 'subshare', 'bgp', 'ospf', 'ss-bgp', 'ss-ospf']
            elif nbr_type.lower() == 'branch-transit':
                permit_proto_list = ['local', 'subshare', 'bgp', 'ospf', 'ss-bgp', 'ss-ospf']
            elif nbr_type.lower() == 'pe-router':
                permit_proto_list = ['local', 'bgp', 'ospf']
        else:
            permit_proto_list = exp_map_list[str(export_map)]
        logging.info("nbr_type: %s, export_map: %s, permit_proto_list: %s" % (nbr_type, export_map, permit_proto_list))
        return permit_proto_list

    def configOSPF(self, sp_idx, sp_session, ospf_cfg):
        """
        ##
        ## OSPF Router Configuration
        ##
           ospf enable
           ospf interface lan1 area <redacted-ip>
           ospf interface lan1 auth-key
           ospf interface lan1 comment
           ospf interface lan1 cost 1
           ospf interface lan1 dead-interval 40
           ospf interface lan1 enable
           ospf interface lan1 hello-interval 10
           ospf interface lan1 message-digest-key 0 md5 *
           ospf interface lan1 retrans-interval 4
           ospf interface lan1 transmit-delay 1
           ospf redistribute bgp
           ospf redistribute local
           ospf redistribute metric bgp 51
           ospf redistribute metric local 71
           ospf redistribute metric shared 61
           ospf redistribute route-tag bgp 851
           ospf redistribute route-tag local 871
           ospf redistribute route-tag shared 861
           ospf router-id <redacted-ip>
        :param sp_session: sp session
        :param ospf_cfg: ospf config
        :return:
        """
        logging.info("Config OSPF: %s" % ospf_cfg)
        bgp_status = self.getBGPStatus(sp_session)
        logging.info("Current BGP status: %s" % bgp_status)
        is_821x = compareApplianceVersion(sp_session, (lab_credentials.get('ip_0368')))
        logging.info("Config OSPF, is_821x: %s" % is_821x)
        if 'ospf' in ospf_cfg:
            logging.info("Router ID can not be modified when BGP or OSPF is enabled. Disable both to modify router-id")
            sp_session.execute("bgp disable")
            sp_session.execute("ospf disable")
        if 'router_id' in ospf_cfg:
            # Router ID can not be modified when BGP or OSPF is enabled. Disable both to modify router-id
            sp_session.execute("ospf router-id %s" % ospf_cfg['router_id'])
        if is_821x:
            # Redistribute routes to SD-WAN Fabric
            ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[sp_idx])
            logging.info("ret_ss_out: %s" % ret_ss_out)
            adv_ospf_flag = 'permit' if ospf_cfg['adv_ospf_to_sp'] == 'enable' else 'deny'
            if 'custom_rtmap_to_subsh' not in ret_ss_out:
                logging.info("Add SD-WAN Fabric Route Redistribution Maps: custom_rtmap_to_subsh")
                ret_ss_out['custom_rtmap_to_subsh'] = {
                    "map_type": "subshare-out",
                    "self": "custom_rtmap_to_subsh",
                    "prio": {
                        "10": {
                            "match": {
                                "src_proto": "local"
                            },
                            "self": 10,
                            "comment": "",
                            "enabled": True,
                            "gms_marked": False,
                            "set": {
                                "action": "permit"
                            }
                        },
                        "20": {
                            "match": {
                                "src_proto": "bgp"
                            },
                            "self": 20,
                            "comment": "",
                            "enabled": True,
                            "gms_marked": False,
                            "set": {
                                "action": "permit"
                            }
                        },
                        "30": {
                            "match": {
                                "src_proto": "ospf"
                            },
                            "self": 30,
                            "comment": "",
                            "enabled": True,
                            "gms_marked": False,
                            "set": {
                                "action": adv_ospf_flag
                            }
                        }
                    }
                }
            else:
                for key in ret_ss_out['custom_rtmap_to_subsh']['prio']:
                    if ret_ss_out['custom_rtmap_to_subsh']['prio'][str(key)]['match']['src_proto'] == 'ospf':
                        ret_ss_out['custom_rtmap_to_subsh']['prio'][str(key)]['set']['action'] = adv_ospf_flag
            res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[sp_idx])
            logging.info("res_ss_out: %s" % res_ss_out)
            sp_session.execute("system auto-subnet route-map custom_rtmap_to_subsh outbound")
            # Redistribute routes to OSPF
            ret_ospf_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, self.sps[sp_idx])
            logging.info("ret_ospf_out: %s" % ret_ospf_out)
            if 'custom_rtmap_to_ospf' not in ret_ospf_out:
                logging.info("Add OSPF Route Redistribution Maps: custom_rtmap_to_ospf")
                ret_ospf_out['custom_rtmap_to_ospf'] = {
                    "map_type": "ospf-out",
                    "self": "custom_rtmap_to_ospf",
                    "prio": {
                        "10": {
                            "match": {
                                "src_proto": "local"
                            },
                            "self": 10,
                            "comment": "",
                            "enabled": True,
                            "gms_marked": False,
                            "set": {
                                "ospf_tag": ospf_cfg['adv_local_to_ospf'][3],
                                "ospf_rtype": ospf_cfg['adv_local_to_ospf'][1],
                                "metric": ospf_cfg['adv_local_to_ospf'][2],
                                "action": "permit" if ospf_cfg['adv_local_to_ospf'][0] else "deny"
                            }
                        },
                        "20": {
                            "match": {
                                "src_proto": "subshare"
                            },
                            "self": 20,
                            "comment": "",
                            "enabled": True,
                            "gms_marked": False,
                            "set": {
                                "ospf_tag": ospf_cfg['adv_sp_to_ospf'][3],
                                "ospf_rtype": ospf_cfg['adv_sp_to_ospf'][1],
                                "metric": ospf_cfg['adv_sp_to_ospf'][2],
                                "action": 'permit' if ospf_cfg['adv_sp_to_ospf'][0] else 'deny'
                            }
                        },
                        "30": {
                            "match": {
                                "src_proto": "bgp"
                            },
                            "self": 30,
                            "comment": "",
                            "enabled": True,
                            "gms_marked": False,
                            "set": {
                                "ospf_tag": ospf_cfg['adv_bgp_to_ospf'][3],
                                "ospf_rtype": ospf_cfg['adv_bgp_to_ospf'][1],
                                "metric": ospf_cfg['adv_bgp_to_ospf'][2],
                                "action": 'permit' if ospf_cfg['adv_bgp_to_ospf'][0] else 'deny'
                            }
                        }
                    }
                }
            else:
                for key in ret_ospf_out['custom_rtmap_to_ospf']['prio']:
                    if ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['match']['src_proto'] == 'local':
                        is_local_permit = 'permit' if ospf_cfg['adv_local_to_ospf'][0] else 'deny'
                        ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['action'] = is_local_permit
                        ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['ospf_rtype'] = ospf_cfg['adv_local_to_ospf'][1]
                        ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['metric'] = ospf_cfg['adv_local_to_ospf'][2]
                        ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['ospf_tag'] = ospf_cfg['adv_local_to_ospf'][3]
                    if ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['match']['src_proto'] == 'subshare':
                        is_local_permit = 'permit' if ospf_cfg['adv_sp_to_ospf'][0] else 'deny'
                        ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['action'] = is_local_permit
                        ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['ospf_rtype'] = ospf_cfg['adv_sp_to_ospf'][1]
                        ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['metric'] = ospf_cfg['adv_sp_to_ospf'][2]
                        ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['ospf_tag'] = ospf_cfg['adv_sp_to_ospf'][3]
                    if ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['match']['src_proto'] == 'bgp':
                        is_local_permit = 'permit' if ospf_cfg['adv_bgp_to_ospf'][0] else 'deny'
                        ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['action'] = is_local_permit
                        ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['ospf_rtype'] = ospf_cfg['adv_bgp_to_ospf'][1]
                        ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['metric'] = ospf_cfg['adv_bgp_to_ospf'][2]
                        ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['ospf_tag'] = ospf_cfg['adv_bgp_to_ospf'][3]
            res_ospf_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, ret_ospf_out, self.sps[sp_idx])
            logging.info("res_ospf_out: %s" % res_ospf_out)
            sp_session.execute("ospf redistribute route-map custom_rtmap_to_ospf outbound")
        else:
            if 'adv_ospf_to_sp' in ospf_cfg:
                sp_session.execute("system auto-subnet ospf-redistribute %s" % ospf_cfg['adv_ospf_to_sp'])
            if 'adv_bgp_to_ospf' in ospf_cfg:
                if ospf_cfg['adv_bgp_to_ospf'][0] == 'enable':
                    sp_session.execute("ospf redistribute bgp")
                    sp_session.execute("ospf redistribute route-type bgp %s" % ospf_cfg['adv_bgp_to_ospf'][1])
                    sp_session.execute("ospf redistribute metric bgp %s" % ospf_cfg['adv_bgp_to_ospf'][2])
                    sp_session.execute("ospf redistribute route-tag bgp %s" % ospf_cfg['adv_bgp_to_ospf'][3])
                else:
                    sp_session.execute("no ospf redistribute bgp")
            if 'adv_sp_to_ospf' in ospf_cfg:
                if ospf_cfg['adv_sp_to_ospf'][0] == 'enable':
                    sp_session.execute("ospf redistribute subnet-shared")
                    sp_session.execute("ospf redistribute route-type shared %s" % ospf_cfg['adv_sp_to_ospf'][1])
                    sp_session.execute("ospf redistribute metric shared %s" % ospf_cfg['adv_sp_to_ospf'][2])
                    sp_session.execute("ospf redistribute route-tag shared %s" % ospf_cfg['adv_sp_to_ospf'][3])
                else:
                    sp_session.execute("no ospf redistribute subnet-shared")
            if 'adv_local_to_ospf' in ospf_cfg:
                if ospf_cfg['adv_local_to_ospf'][0] == 'enable':
                    sp_session.execute("ospf redistribute local")
                    sp_session.execute("ospf redistribute route-type local %s" % ospf_cfg['adv_local_to_ospf'][1])
                    sp_session.execute("ospf redistribute metric local %s" % ospf_cfg['adv_local_to_ospf'][2])
                    sp_session.execute("ospf redistribute route-tag local %s" % ospf_cfg['adv_local_to_ospf'][3])
                else:
                    sp_session.execute("no ospf redistribute local")
        sp_session.execute("wr m")
        if 'interfaces' in ospf_cfg:
            self.removeExistOSPFInterfaces(sp_session)
            for arr in ospf_cfg['interfaces']:
                sp_session.execute("wr m")
                sp_session.execute("no ospf interface %s" % arr[0])
                time.sleep(10)
                sp_session.execute("ospf interface %s area %s" % (arr[0], arr[1]))
                sp_session.execute("wr m")
                # time.sleep(10)
                # sp_session.execute("ospf interface %s cost %s" % (arr[0], arr[2]))
                # sp_session.execute("ospf interface %s priority %s" % (arr[0], arr[3]))
                # sp_session.execute("ospf interface %s %s" % (arr[0], arr[4]))
                # sp_session.execute("ospf interface %s hello-interval %s" % (arr[0], arr[5]))
                # sp_session.execute("ospf interface %s dead-interval %s" % (arr[0], arr[6]))
                # sp_session.execute("ospf interface %s transmit-delay %s" % (arr[0], arr[7]))
                # sp_session.execute("ospf interface %s retrans-interval %s" % (arr[0], arr[8]))
                # if arr[9][0] == 'None':
                #     # sp_session.execute("no ospf interface %s auth-key" % arr[0])
                #     # sp_session.execute("no ospf interface %s message-digest-key" % arr[0])
                #     continue
                # elif arr[9][0] == 'Text':
                #     #sp_session.execute("no ospf interface %s message-digest-key" % arr[0])
                #     sp_session.execute("ospf interface %s auth-key %s" % (arr[0], arr[9][1]))
                # elif arr[9][0] == 'MD5':
                #     # sp_session.execute("no ospf interface %s auth-key" % arr[0])
                #     md5_auth_cmd = "ospf interface %s message-digest-key %s md5 %s" % (arr[0], arr[9][1], arr[9][2])
                #     sp_session.execute(md5_auth_cmd)
                # if arr[10]:
                #     sp_session.execute("ospf interface %s comment %s" % (arr[0], arr[10]))
        sp_session.execute("ospf %s" % ospf_cfg['ospf'])
        logging.info("Restore BGP status: %s" % bgp_status)
        sp_session.execute("bgp %s" % bgp_status)
        sp_session.execute("wr m")
        time.sleep(60)
        sp_session.execute("show ospf summary")
        time.sleep(10)
        sp_session.execute("show ospf neighbor")

    def configOSPFOutboundRouteMap(self, sp_idx, rtmap_ospf):
        ret_ospf_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, self.sps[sp_idx])
        logging.info("ret_ospf_out(get): %s" % ret_ospf_out)
        for key in rtmap_ospf:
            ret_ospf_out[str(key)] = rtmap_ospf[str(key)]
        logging.info("ret_ospf_out(post): %s" % ret_ospf_out)
        res_ospf_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, ret_ospf_out, self.sps[sp_idx])
        logging.info("res_ospf_out: %s" % res_ospf_out)
        time.sleep(5)

    def configOSPF821x(self, sp_idx, sp_session, ospf_cfg):
        """
        ##
        ## OSPF Router Configuration
        ##
           ospf enable
           ospf interface lan1 area <redacted-ip>
           ospf interface lan1 auth-key
           ospf interface lan1 comment
           ospf interface lan1 cost 1
           ospf interface lan1 dead-interval 40
           ospf interface lan1 enable
           ospf interface lan1 hello-interval 10
           ospf interface lan1 message-digest-key 0 md5 *
           ospf interface lan1 retrans-interval 4
           ospf interface lan1 transmit-delay 1
           ospf redistribute bgp
           ospf redistribute local
           ospf redistribute metric bgp 51
           ospf redistribute metric local 71
           ospf redistribute metric shared 61
           ospf redistribute route-tag bgp 851
           ospf redistribute route-tag local 871
           ospf redistribute route-tag shared 861
           ospf router-id <redacted-ip>
        :param sp_session: sp session
        :param ospf_cfg: ospf config
        :return:
        """
        logging.info("Config OSPF: %s" % ospf_cfg)
        bgp_status = self.getBGPStatus(sp_session)
        logging.info("Router ID can not be modified when BGP or OSPF is enabled. Disable both to modify router-id")
        sp_session.execute("bgp disable")
        sp_session.execute("ospf disable")
        sp_session.execute("ospf router-id %s" % ospf_cfg['router_id'])
        sp_session.execute("ospf redistribute route-map %s outbound" % ospf_cfg['route_map'])
        self.removeExistOSPFInterfaces(sp_session)
        for arr in ospf_cfg['interfaces']:
            sp_session.execute("wr m")
            sp_session.execute("no ospf interface %s" % arr[0])
            time.sleep(10)
            sp_session.execute("ospf interface %s area %s" % (arr[0], arr[1]))
            sp_session.execute("wr m")
            # time.sleep(10)
            # sp_session.execute("ospf interface %s cost %s" % (arr[0], arr[2]))
            # sp_session.execute("ospf interface %s priority %s" % (arr[0], arr[3]))
            # sp_session.execute("ospf interface %s %s" % (arr[0], arr[4]))
            # sp_session.execute("ospf interface %s hello-interval %s" % (arr[0], arr[5]))
            # sp_session.execute("ospf interface %s dead-interval %s" % (arr[0], arr[6]))
            # sp_session.execute("ospf interface %s transmit-delay %s" % (arr[0], arr[7]))
            # sp_session.execute("ospf interface %s retrans-interval %s" % (arr[0], arr[8]))
            # if arr[9][0] == 'None':
            #     # sp_session.execute("no ospf interface %s auth-key" % arr[0])
            #     # sp_session.execute("no ospf interface %s message-digest-key" % arr[0])
            #     continue
            # elif arr[9][0] == 'Text':
            #     #sp_session.execute("no ospf interface %s message-digest-key" % arr[0])
            #     sp_session.execute("ospf interface %s auth-key %s" % (arr[0], arr[9][1]))
            # elif arr[9][0] == 'MD5':
            #     # sp_session.execute("no ospf interface %s auth-key" % arr[0])
            #     md5_auth_cmd = "ospf interface %s message-digest-key %s md5 %s" % (arr[0], arr[9][1], arr[9][2])
            #     sp_session.execute(md5_auth_cmd)
            # if arr[10]:
            #     sp_session.execute("ospf interface %s comment %s" % (arr[0], arr[10]))
        sp_session.execute("ospf %s" % ospf_cfg['ospf'])
        sp_session.execute("bgp %s" % bgp_status)
        sp_session.execute("wr m")

    def removeExistOSPFInterfaces(self, sp_sess):
        logging.info("We should clean all exist ospf interfaces first before the test")
        applianceCliToShell(sp_sess)
        # ospf_if_output = sp_sess.execute("sc sh run | grep 'ospf interface' | grep 'area'", timeout=60)
        ospf_if_output = sp_sess.execute("sc sh run | grep 'ospf segment 0 interface' | grep 'area'", timeout=60)
        logging.info("ospf_if_output: %s" % ospf_if_output)
        # ospf interface lan1 area <redacted-ip>
        if_rows = ospf_if_output.splitlines()
        ospf_if_names = []
        for ospf_if in if_rows:
            # lan1
            # ospf_if_names.append(ospf_if.strip().split()[2])
            ospf_if_names.append(ospf_if.strip().split()[4])
        logging.info("ospf_if_names: %s" % ospf_if_names)
        for name in ospf_if_names:
            sp_sess.execute("sc no ospf interface %s" % name)
            time.sleep(2)
        applianceShellToCli(sp_sess)

    def getBGPPeers(self, sp_session, ret_format='nbr_table'):
        beyond_82 = compareApplianceVersion(sp_session, '8.2')
        logging.info("beyond_82: %s" % beyond_82)
        logging.info("Get BGP Peers: %s" % ret_format)
        output = self.getBGPInfo(sp_session, 'neighbors')
        if ret_format in ['nbr_count', 'nbr_table', 'nbr_full']:
            # return only the nbr count
            if ret_format == 'nbr_count':
                return int(re.findall(r'BGP Neighbor Table:\s+(.*\d)', output, re.M)[0].strip())
            elif ret_format == 'nbr_table':
                # nbr_list: [[Local IP, Nbr IP, Router ID, ASN, State]]
                nbr_list = []
                nbr_rows = output.split("\r\n")
                for i, rs in enumerate(nbr_rows):
                    if 'Up Time:' in rs.strip():
                        rsm = nbr_rows[i-2].strip() if beyond_82 else nbr_rows[i-1].strip()
                        logging.info("Matched nbr: %s" % rsm)
                        nbr_list.append(rsm.split())
                logging.info('nbr_list: %s' % nbr_list)
                return nbr_list
            elif ret_format == 'nbr_full':
                return output

    def getBGPPeerExportMap(self, sp_session, nbr_ip):
        beyond_82 = compareApplianceVersion(sp_session, '8.2')
        output = self.getBGPInfo(sp_session, 'neighbors')
        nbr_export_map = []
        rows = output.split("\r\n")
        for num, line in enumerate(rows):
            first_char = line.strip()[:1]
            if first_char.isdigit():
                logging.info("Matched nbr: %s" % line)
                nbr_tmp = line.strip().split()
                if nbr_tmp[1] == nbr_ip:
                    get_nbr_exp_row = (num + 4) if beyond_82 else (num + 3)
                    export_map = re.findall(r'Route types permitted for export:\s+(.*\w)', rows[get_nbr_exp_row])
                    logging.info("rows[%s]: %s" % (get_nbr_exp_row, rows[get_nbr_exp_row]))
                    logging.info("export_map: %s" % export_map)
                    if len(export_map) > 0:
                        nbr_export_map = export_map[0].strip().split()
                    break
        logging.info('BGP Peer [%s] Export Map: %s' % (nbr_ip, nbr_export_map))
        return nbr_export_map

    def verifyBGPPeerNbrTypeAndExportMap(self, sp_session, bgp_nbr):
        expected_types = {
            'Branch': [
                'Local Shared BGP-Br BGP-Br-Transit PE BGP-Remote BGP-Remote-Transit',
                'Lcl Shared BGP-Br BGP-Tr BGP-PE BGP-Rem BGP-Rem-Tr',
                'Lcl Shared BGP-Br BGP-Tr BGP-PE BGP-Rem BGP-Rem-Tr OSPF OSPF-Rem'
            ],
            'Branch-transit': [
                'Local Shared BGP-Br BGP-Br-Transit PE BGP-Remote',
                'Lcl Shared BGP-Br BGP-Tr BGP-PE BGP-Rem'
            ],
            'PE-router': [
                'Local BGP-Br BGP-Br-Transit',
                'Lcl BGP-Br BGP-Tr'
            ]
        }
        beyond_82 = compareApplianceVersion(sp_session, '8.2')
        output = self.getBGPInfo(sp_session, 'neighbors')
        ret = False
        rows = output.split("\r\n")
        for num, line in enumerate(rows):
            first_char = line.strip()[:1]
            if first_char.isdigit():
                logging.info("Matched nbr: %s" % line)
                nbr_tmp = line.strip().split()
                peer_ip = nbr_tmp[1]
                get_nbr_typ_row = (num + 3) if beyond_82 else (num + 2)
                get_nbr_exp_row = (num + 4) if beyond_82 else (num + 3)
                peer_type = re.findall(r'Nbr Type:\s+(.*\w)', rows[get_nbr_typ_row].split(',')[0])[0]
                peer_export_map = re.findall(r'Route types permitted for export:\s+(.*\w)', rows[get_nbr_exp_row])[0]
                logging.info("Nbr: %s, Type: %s, Export Route: %s" % (peer_ip, peer_type, peer_export_map))
                for nbr in bgp_nbr:
                    if nbr[0] == peer_ip:
                        if nbr[4] == peer_type and peer_export_map in expected_types[str(peer_type)]:
                            ret = True
                        else:
                            ret = False
                if not ret:
                    break
        return ret

    def verifyBGPShowSeriousAndLegitErrors(self, sp_session):
        output = self.getBGPInfo(sp_session, 'summary')
        ret = False
        last_error = re.findall(r'Last error:\s+(.*\w);', output, re.M)
        logging.info("Last error: %s" % last_error)
        #subcode = int(re.findall(r'subcode:\s+(.*\d+)', output, re.M)[0])
        #logging.info("subcode: %d" % subcode)
        if len(last_error) >= 0:
            # last_error could be one of these:
            # 'Route Add Scope Mismatch'
            # 'Route Delete Scope Mismatch'
            # 'MIB Test Failure'
            ret = True
        return ret

    def getBGPPeerState(self, sp_session, nbr_ip):
        rows = self.getBGPPeers(sp_session, 'nbr_table')
        nbr_state = ''
        for row in rows:
            if row[1].strip() == nbr_ip.strip():
                # ['<redacted-ip>', '<redacted-ip>', '<redacted-ip>', '302', 'Established']
                # ['0.0.0.0', '<redacted-ip>', '<redacted-ip>', '302', 'Admin', 'Down']
                if len(row) == 5:
                    # Idle, Connect, Active, OpenSent, OpenConfirm, Established
                    nbr_state = row[-1].strip()
                elif len(row) == 6:
                    # Admin Down, Admin Up
                    nbr_state = row[-2].strip() + " " + row[-1].strip()
                logging.info("BGP Peer: %s, State: %s" % (nbr_ip, nbr_state))
                break
        return nbr_state

    def verifyBGPPeerState(self, sp_session, nbr_ip, expected_state='Established'):
        time.sleep(10)
        ret = False
        if expected_state=="Active":
            expected_state=["Active", "Idle", "Connect"]
        else:
            expected_state=[expected_state]
        for j in range(30):
            logging.info("Loop: %s" % j)
            state = self.getBGPPeerState(sp_session, nbr_ip)
            if state.strip() in [s.strip() for s in expected_state]:
                ret = True
                break
            time.sleep(10)
        return ret

    def createMD5Pwd(self, pwd=''):
        if pwd:
            md5_pwd = hashlib.md5(pwd.encode("utf")).hexdigest()
        else:
            pwd = genRandomChar("alphabet", 8)
            md5_pwd = hashlib.md5(pwd.encode("utf")).hexdigest()
        return md5_pwd

    def configBGPPeerPwd(self, sp_session, nbr_ip, pwd):
        logging.info("BGP Peer: %s, Enable MD5 Password: %s" % (nbr_ip, pwd))
        if pwd != '':
            sp_session.execute('bgp neighbor %s password %s' % (nbr_ip, pwd))
        else:
            sp_session.execute('no bgp neighbor %s password' % nbr_ip)

    def getBGPPeerPwd(self, sp_session, nbr_ip):
        # For security reasons the md5 config password support has been changed,
        # So that it is not included in the output of cli: show running-config
        run_conf = sp_session.execute('sh run').split('\r\n')
        pwd_find = 'bgp neighbor %s password' % nbr_ip
        nbr_pwd = ''
        for row in run_conf:
            if row.strip().startswith('bgp'):
                if pwd_find in row:
                    nbr_pwd = row.strip().split()[-1]
                    logging.info("Matched BGP Peer: %s" % row.strip())
                    logging.info("BGP Peer Password: %s" % nbr_pwd)
        return nbr_pwd

    def addSubnet(self, sp_session, subnet=[]):
        is_821x = compareApplianceVersion(sp_session, (lab_credentials.get('ip_0368')))
        for i, sn in enumerate(subnet):
            sp_session.execute('no subnet %s' % sn[0])
            sp_session.execute('subnet %s' % sn[0])
            if not is_821x:
                sp_session.execute('subnet %s metric %s' % (sn[0], sn[1]))
                # sp_session.execute('subnet %s local %s' % (sn[0], sn[2]))
                sp_session.execute('subnet %s advertize %s' % (sn[0], sn[3]))
                sp_session.execute('subnet %s advertize-bgp %s' % (sn[0], sn[4]))
                sp_session.execute('subnet %s exclude %s' % (sn[0], sn[5]))
                sp_session.execute('subnet %s advertize-ospf %s' % (sn[0], sn[6]))
                sp_session.execute('subnet %s comment "%s"' % (sn[0], str(sn[7])))
        time.sleep(2)
        ret = self.getSubnet(sp_session, 'configured')
        return ret

    def getMaxSubnet(self, sp_session, subnet_type='', loops=8, interval=10):
        cmd = "sh subnet %s" % subnet_type
        logging.info("Loop %d times to get max subnet with cmd: %s" % (loops, cmd))
        ret_tmp = []
        len_tmp = 0
        for num in range(0, loops):
            ret = sp_session.execute(cmd)
            ret_len = len(ret)
            logging.info("cmd: %s, loop: %d/%d, ret size: %d" % (cmd, num + 1, loops, ret_len))
            rows = ret.split('\r\n')
            # consider exist subnet only if ret more than 3 rows
            if len(rows) >= 2 and len_tmp < ret_len:
                ret_tmp = rows[2:]
                len_tmp = ret_len
            # no need to loop
            if num >= loops/2 and ret_len <= len_tmp:
                break
            # sleep interval seconds and try again
            if num < loops - 1:
                logging.info("Sleep %d seconds and try again" % interval)
                time.sleep(interval)
        ret_max = [x.strip() for x in ret_tmp]
        output = list(set(ret_max))
        logging.info("getMaxSubnet output: %s" % len(output))
        return output

    def getSubnet(self, sp_session, subnet_type='', loops=8):
        beyond_817 = compareApplianceVersion(sp_session, '8.1.7')
        subnet_ret = []
        # subnet_type: value can be ''/bgp/configured/learned
        rows = self.getMaxSubnet(sp_session, subnet_type, loops=loops)
        if rows:
            for i, row in enumerate(rows):
                subnet = row.strip().split(' ') if beyond_817 else row.strip().split(':')
                is_subnet = True if subnet[0][:1].isdigit() else False
                # Skip 0.0.0.0/0 AUTO subnet
                is_full_zero_network = False if (subnet[0] == ('0.0.0.0/0') and 'AUTO' in subnet) else True
                if is_subnet and is_full_zero_network:
                    subnet_ret.append(subnet[0].strip())
        logging.info("Get Appliance [%s] Subnet: %s" % (subnet_type, str(subnet_ret)))
        logging.info(subnet_ret)
        return subnet_ret

    def getImportSubnet(self, sp_session, nbr_ip):
        beyond_817 = compareApplianceVersion(sp_session, '8.1.7')
        subnet_ret = []
        rows = self.getMaxSubnet(sp_session, 'bgp')
        # learned from <redacted-ip>
        matched_str = 'learned from %s' % nbr_ip
        # LRN_BGP/BR,<redacted-ip>
        matched_str_1 = 'LRN_BGP'
        matched_str_2 = ',%s' % nbr_ip
        if rows:
            for i, row in enumerate(rows):
                # line starts with digit is route
                is_route = str(row.strip())[:1].isdigit()
                if is_route:
                    if not beyond_817:
                        subnet = row.strip().split(':')
                        if matched_str in row:
                            subnet_ret.append(subnet[0].strip())
                    else:
                        # ['<redacted-ip>/32', ..., 'LRN_BGP/BR,<redacted-ip> ADV_BGP,ADV_OSPF']
                        subnet = row.strip().split('   ')  # use more than 2 spaces to split
                        if matched_str_1 in row.strip() and matched_str_2 in row.strip():
                            subnet_ret.append(subnet[0].strip())
        logging.info("Subnet imported from: %s" % nbr_ip)
        logging.info(subnet_ret)
        return subnet_ret

    def getBGPPeerRouteMap(self, sp_session, nbr_ip, exp_dir='outbound'):
        """
        [admin@DC-ECV root]# sc sh run | grep 'neighbor <redacted-ip> route-map' | grep outbound
        bgp neighbor <redacted-ip> route-map default_rtmap_bgp_outbound_br outbound
        :param sp_session: sp session
        :param nbr_ip: <redacted-ip>
        :param exp_dir: outbound
        :return: default_rtmap_bgp_outbound_br
        """
        exp_dir = 'inbound' if exp_dir == 'inbound' else 'outbound'
        exp_cmd = "sc sh run | grep 'neighbor %s route-map' | grep %s" % (nbr_ip, exp_dir)
        applianceCliToShell(sp_session)
        output = sp_session.execute(exp_cmd, timeout=60)
        m=re.search('route-map[ ]+([^ ]+) ',output)
        if m == None:
            logging.info("Failed to get route-map name")
            return False
        exp_map = m.group(1)
        applianceShellToCli(sp_session)
        logging.info("nbr_ip: %s, exp_dir: %s, route map: %s" % (nbr_ip, exp_dir, exp_map))
        return exp_map

    def verifySubnetMatchRouteMapRules(self, sp_session, nbr_rtmap_rules, sn_proto, sn_str):
        sn_adv_permit = False
        # sort out prio to be asc first
        rt_rule_keys = sorted(list({int(k) for k in sorted(nbr_rtmap_rules["prio"])}))
        for key in rt_rule_keys:
            sn_match_this_rule = False
            rt_rule = nbr_rtmap_rules["prio"][str(key)]
            # check only if the rule enable
            if rt_rule["enabled"]:
                # first to check match proto
                if rt_rule["match"]["src_proto"][:7] == sn_proto[:7]:
                    if 'prefix' not in rt_rule["match"]:
                        if rt_rule["set"]["action"] == 'deny':
                            sn_adv_permit = False
                        elif rt_rule["set"]["action"] == 'permit':
                            sn_adv_permit = True
                        # break when proto match
                        sn_match_this_rule = True
                    elif 'prefix' in rt_rule["match"]:
                        # break when prefix match
                        is_subnet_of = False
                        for pf in rt_rule["match"]['prefix'].split('|'):
                            route_vs = ipaddress.ip_network(str(sn_str))
                            route_ss = ipaddress.ip_network(str(pf))
                            is_subnet_of = route_vs.subnet_of(route_ss)
                            if is_subnet_of:
                                break
                        if sn_str in rt_rule["match"]['prefix'] or is_subnet_of:
                            if rt_rule["set"]["action"] == 'deny':
                                sn_adv_permit = False
                            elif rt_rule["set"]["action"] == 'permit':
                                sn_adv_permit = True
                            sn_match_this_rule = True
                    # then check bgp communities and ospf tags if match
                    if sn_adv_permit:
                        # check if bgp communities match
                        if 'comm_flt' in rt_rule["match"]:
                            # comm_flt: '123:456|789:900|1234:567'
                            exp_comm = str(rt_rule["match"]['comm_flt']).strip()
                            sn_adv_permit = self.verifyRouteMatchBGPCommunities(sp_session, sn_proto, sn_str, exp_comm)
                        # check if ospf tags match
                        if 'ospf_tag' in rt_rule["match"]:
                            # ospf_tag: '8241'
                            exp_tags = int(rt_rule["match"]['ospf_tag'])
                            sn_adv_permit = self.verifyRouteMatchOSPFTags(sp_session, sn_proto, sn_str, exp_tags)
                    # break because the route have match this prio
                    if sn_match_this_rule:
                        logging.info("sn_proto: %s, sn_str: %s, match rule: %s, sn_adv_permit: %s" % (sn_proto, sn_str, key, sn_adv_permit))
                        break
        return sn_adv_permit

    def verifyRouteMatchBGPCommunities(self, sp_session, sn_proto, sn_str, rt_exp_comm):
        logging.info("sn_proto: %s, sn_str: %s, rt_exp_comm: %s" % (sn_proto, sn_str, rt_exp_comm))
        is_bgp_comm_match = False
        applianceCliToShell(sp_session)
        if sn_proto == 'bgp':
            cmd_bgp = "sc sh subnet bgp | grep 'BGP,' | grep '%s'" % sn_str
            out_tmp = sp_session.execute(cmd_bgp, timeout=60)
            rt_act_comm = str(out_tmp).strip().split()[5]
        elif sn_proto == 'ss-bgp':
            cmd_bgp = "sc sh subnet bgp | grep 'LRN_SPS,' | grep '%s'" % sn_str
            out_tmp = sp_session.execute(cmd_bgp, timeout=60)
            rt_act_comm = str(out_tmp).strip().split()[4]
        elif sn_proto == 'subshare':
            cmd_bgp = "sc sh subnet learned | grep '%s'" % sn_str
            out_tmp = sp_session.execute(cmd_bgp, timeout=60)
            out_lines = out_tmp.splitlines()
            for line in out_lines:
                # matched the one without keyword ADV
                if 'ADV' not in line.strip():
                    rt_act_comm = str(line).strip().split()[4]
                    break
        for comm in rt_exp_comm.split('|'):
            if comm in rt_act_comm:
                is_bgp_comm_match = True
                break
        logging.info("rt_act_comm: %s, is_bgp_comm_match: %s" % (rt_act_comm, is_bgp_comm_match))
        applianceShellToCli(sp_session)
        return is_bgp_comm_match

    def verifyRouteMatchOSPFTags(self, sp_session, sn_proto, sn_str, rt_exp_tags):
        logging.info("sn_proto: %s, sn_str: %s, rt_exp_tags: %s" % (sn_proto, sn_str, rt_exp_tags))
        is_ospf_tags_match = False
        applianceCliToShell(sp_session)
        if sn_proto == 'ss-ospf':
            cmd_ospf = "sc sh subnet ospf | grep 'LRN_OSPF' | grep '%s'" % sn_str
            out_tmp = sp_session.execute(cmd_ospf, timeout=60)
            rt_act_tags = str(out_tmp).strip().split()[3]
            if int(rt_act_tags) == int(rt_exp_tags):
                is_ospf_tags_match = True
        else:
            cmd_ospf = "sc sh subnet ospf | grep 'LRN_OSPF,' | grep '%s'" % sn_str
            out_tmp = sp_session.execute(cmd_ospf, timeout=60)
            rt_act_tags = str(out_tmp).strip().split()[4]
            if int(rt_act_tags) == int(rt_exp_tags):
                is_ospf_tags_match = True
        logging.info("rt_act_tags: %s, is_ospf_tags_match: %s" % (rt_act_tags, is_ospf_tags_match))
        applianceShellToCli(sp_session)
        return is_ospf_tags_match

    def checkAndKeepBestRoutesOnly(self, sp_idx, sp_session):
        # Route Selection Criteria: Longest Match > Admin Distance > MED > Peer Priority > Random;
        # Source Type: local, bgp, ospf, subshare, ss-bgp, ss-ospf
        # Admin Distance : Local = 1, Sub-Shared = 10, BGP-Rem = 15, OSPF-REM = 15, EBGP = 20, OSPF = 110, IBGP = 200
        # {
        #   "ebgp": 20,
        #   "ibgp": 200,
        #   "local": 1,
        #   "ospf": 110,
        #   "sub_shared": 10,
        #   "sub_shared_bgp": 15,
        #   "sub_shared_ospf": 15
        # }
        # ret_best_routes: {
        #     'prefix': [prefix, nexthop, admin_distance, med, details]
        # }
        logging.info("Get default Admin Distance settings")
        ret_ad = applianceGetBySp(RestURL.ADMIN_DISTANCE, self.sps[sp_idx])
        logging.info("Admin Distance: %s" % ret_ad)
        ret_best_routes = {}
        ret_routes = self.getMaxSubnet(sp_session)
        for i, sn_row in enumerate(ret_routes):
            is_route = str(sn_row.strip())[:1].isdigit()
            if is_route:
                sn_from = sn_row.strip()
                is_f_1 = 'LOCAL' in sn_from
                is_f_10 = 'LRN_SPS,' in sn_from and ',LRN_BGP' not in sn_from and ',LRN_OSPF' not in sn_from
                is_f_15_b = ',LRN_BGP' in sn_from
                is_f_15_o = ',LRN_OSPF' in sn_from
                is_f_20 = 'EBGP,' in sn_from
                is_f_110 = 'OSPF,' in sn_from
                is_f_200 = 'IBGP,' in sn_from
                subnet = sn_from.split()
                # logging.info("subnet: %s" % subnet)
                sn_prefix = subnet[0]
                if is_f_1:
                    sn_nexthop = subnet[1] if '.' in subnet[1] else ''
                    sn_ad = ret_ad['local']
                    sn_med = subnet[2] if '.' in subnet[1] else subnet[1]
                    sn_detail = subnet[-1]
                elif is_f_10:
                    sn_nexthop = ''
                    sn_ad = ret_ad['sub_shared']
                    sn_med = subnet[1]
                    sn_detail = subnet[-1]
                elif is_f_15_o:
                    sn_nexthop = ''
                    sn_ad = ret_ad['sub_shared_ospf']
                    sn_med = subnet[1]
                    sn_detail = subnet[-2] if 'LRN_OSPF' in subnet[-2] else subnet[-1]
                elif is_f_15_b:
                    sn_nexthop = ''
                    sn_ad = ret_ad['sub_shared_bgp']
                    sn_med = subnet[1]
                    sn_detail = subnet[-2] if 'LRN_BGP' in subnet[-2] else subnet[-1]
                elif is_f_20:
                    sn_nexthop = subnet[1]
                    sn_ad = ret_ad['ebgp']
                    sn_med = subnet[2]
                    sn_detail = subnet[-2] if 'EBGP,' in subnet[-2] else subnet[-1]
                elif is_f_110:
                    sn_nexthop = subnet[1]
                    sn_ad = ret_ad['ospf']
                    sn_med = subnet[2]
                    sn_detail = subnet[-2] if 'OSPF,' in subnet[-2] else subnet[-1]
                elif is_f_200:
                    sn_nexthop = subnet[1]
                    sn_ad = ret_ad['ibgp']
                    sn_med = subnet[2]
                    sn_detail = subnet[-2] if 'IBGP,' in subnet[-2] else subnet[-1]
                # check prefix
                if sn_prefix in ret_best_routes:
                    sn_br = ret_best_routes[str(sn_prefix)]
                    # same prefix then check lower ad
                    if sn_ad < sn_br[2]:
                        ret_best_routes[str(sn_prefix)] = [sn_prefix, sn_nexthop, sn_ad, sn_med, sn_detail]
                    #  same prefix and ad then check lower med
                    elif sn_ad == sn_br[2] and sn_med < sn_br[3]:
                        ret_best_routes[str(sn_prefix)] = [sn_prefix, sn_nexthop, sn_ad, sn_med, sn_detail]
                    # TODO: same prefix and ad(e.g. 15) and med then check peer priority
                    # TODO: same prefix and ad(e.g. 15) and med and peer priority then check ospf over bgp
                else:
                    if not (sn_prefix == ('0.0.0.0/0') and 'AUTO' in sn_from):
                        ret_best_routes[str(sn_prefix)] = [sn_prefix, sn_nexthop, sn_ad, sn_med, sn_detail]
        logging.info("ret_ad: %s" % ret_ad)
        logging.info("ret_best_routes: %s" % ret_best_routes)
        return ret_best_routes

    def filterSubnetTablesByOutboundRules(self, sp_idx, sp_session, nbr_ip, expMap=[]):
        # get bgp peer outbound route map
        nbr_outbound_map = self.getBGPPeerRouteMap(sp_session, nbr_ip, 'outbound')
        ret_bgp_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[sp_idx])
        logging.info("ret_bgp_out: %s" % ret_bgp_out)
        nbr_rtmap_rules = ret_bgp_out[str(nbr_outbound_map)]
        logging.info("nbr_rtmap_rules: %s" % nbr_rtmap_rules)
        subnet_ret = []
        subnet_sum = {
            'local': [],
            'subshare': [],
            'bgp': [],
            'ospf': [],
            'ss-bgp': [],
            'ss-ospf': []
        }
        # nbr ip address unicode
        nbr_ip_address = ipaddress.ip_address(str(nbr_ip))
        # user space routing subnet format string
        matched_str_2 = ',%s' % nbr_ip
        # We only advertise the best route, so remove those duplicate but not the best routes
        # ret_best_routes: {
        #     'prefix': [prefix, nexthop, admin_distance, med, details]
        # }
        ret_best_routes = self.checkAndKeepBestRoutesOnly(sp_idx, sp_session)
        for key in ret_best_routes:
            sn_best = ret_best_routes[str(key)]
            # subnet prefix
            sn_str = sn_best[0]
            # subnet next-hop
            sn_nh = sn_best[1]
            # subnet admin distance
            sn_ad = sn_best[2]
            # subnet med
            sn_med = sn_best[3]
            # subnet details
            sd_str = sn_best[4]
            # exclude subnet of nbr_ip itself
            sn_not_myself = nbr_ip_address not in ipaddress.ip_network(str(sn_str))
            # exclude those subnet with next hop is nbr_ip itself
            sn_nh_not_nbr_ip = True if sn_nh != nbr_ip else False
            # exclude those subnet learned from nbr_ip itself
            sn_not_from_myself = True if (matched_str_2 not in sd_str) else False
            if sn_not_myself and sn_nh_not_nbr_ip and sn_not_from_myself:
                if 'LOCAL' in sd_str:
                    # Configured route with nexthop is the peer ip will NOT be advertised to that peer
                    if sn_nh != nbr_ip:
                        if self.verifySubnetMatchRouteMapRules(sp_session, nbr_rtmap_rules, 'local', sn_str):
                            subnet_sum['local'].append(sn_str)
                elif 'LRN_SPS' in sd_str and 'LRN_BGP' not in sd_str and 'LRN_OSPF' not in sd_str:
                    if self.verifySubnetMatchRouteMapRules(sp_session, nbr_rtmap_rules, 'subshare', sn_str):
                        subnet_sum['subshare'].append(sn_str)
                elif 'LRN_BGP' in sd_str and 'LRN_SPS' not in sd_str:
                    if self.verifySubnetMatchRouteMapRules(sp_session, nbr_rtmap_rules, 'bgp', sn_str):
                        subnet_sum['bgp'].append(sn_str)
                elif 'LRN_BGP' in sd_str and 'LRN_SPS' in sd_str:
                    if self.verifySubnetMatchRouteMapRules(sp_session, nbr_rtmap_rules, 'ss-bgp', sn_str):
                        subnet_sum['ss-bgp'].append(sn_str)
                elif 'LRN_OSPF' in sd_str and 'LRN_SPS' not in sd_str:
                    if self.verifySubnetMatchRouteMapRules(sp_session, nbr_rtmap_rules, 'ospf', sn_str):
                        subnet_sum['ospf'].append(sn_str)
                elif 'LRN_OSPF' in sd_str and 'LRN_SPS' in sd_str:
                    if self.verifySubnetMatchRouteMapRules(sp_session, nbr_rtmap_rules, 'ss-ospf', sn_str):
                        subnet_sum['ss-ospf'].append(sn_str)
        logging.info("subnet_sum: %s" % subnet_sum)
        logging.info("nbr_rtmap_rules: %s" % nbr_rtmap_rules)
        for key in subnet_sum:
            subnet_ret += subnet_sum[str(key)]
        logging.info("Export Subnet: %s" % str(subnet_ret))
        return subnet_ret

    def getExportSubnet(self, sp_idx, sp_session, nbr_ip, expMap=[]):
        is_821x = compareApplianceVersion(sp_session, (lab_credentials.get('ip_0368')))
        logging.info("getExportSubnet, is_821x: %s" % is_821x)
        if is_821x:
            logging.info("Introduced inbound/outbound route map on VXOA 8.2.1+")
            self.sp_vxoa_821 = 1
            logging.info("self.sp_vxoa_821: %s" % self.sp_vxoa_821)
            # filter subnet table according to the outbound route map rules to get export subnet
            subnet_ret = self.filterSubnetTablesByOutboundRules(sp_idx, sp_session, nbr_ip)
            return subnet_ret
        else:
            beyond_8194 = compareApplianceVersion(sp_session, (lab_credentials.get('ip_0359')))
            logging.info("beyond_8194: %s" % beyond_8194)
            bgp_peers_type = self.getBGPPeersType() if beyond_8194 else {}
            beyond_817 = True if beyond_8194 else compareApplianceVersion(sp_session, '8.1.7')
            logging.info("beyond_817: %s" % beyond_817)

            if len(expMap) == 0:
                expMap = self.getBGPPeerExportMap(sp_session, nbr_ip)
            # Route types permitted for export:
            # Local Shared BGP-Br BGP-Br-Transit PE BGP-Remote BGP-Remote-Transit

            # Local: Locally configured
            is_local = ('Local' in expMap or 'Lcl' in expMap)
            # Shared: Learned via subnet sharing
            is_shared = ('Shared' in expMap)
            # BGP-Br: Learned from a local BGP branch peer
            is_bgp_br = ('BGP-Br' in expMap)
            # BGP-Br-Transit: Learned from a local BGP branch-transit peer
            is_bgp_bt = ('BGP-Br-Transit' in expMap or 'BGP-Tr' in expMap)
            # PE: Learned from a local BGP PE router
            is_bgp_pe = ('PE' in expMap or 'BGP-PE' in expMap)
            # BGP-Remote: Remote BGP(learned via subnet sharing, but originally from a BGP peer)
            is_bgp_rm = ('BGP-Remote' in expMap or 'BGP-Rem' in expMap)
            # BGP-Remote-Transit:
            # Remote BGP branch-transit peer(learned via subnet sharing, but originally a BGP-transit peer)
            is_bgp_rt = ('BGP-Remote-Transit' in expMap or 'BGP-Rem-Tr' in expMap)
            # OSPF: Learned from a local OSPF peer
            is_local_ospf = ('OSPF' in expMap)
            # OSPF-REM: Learned from a Remote OSPF peer
            is_remote_ospf = ('OSPF-Rem' in expMap)

            # exclude the routes learned from vr_ip itself
            matched_str = 'learned from %s' % nbr_ip

            # user space routing subnet format string
            matched_str_2 = ',%s' % nbr_ip

            # nbr ip address unicode
            nbr_ip_address = ipaddress.ip_address(str(nbr_ip))

            subnet_ret = []
            subnet_sum = {
                'Lcl': [],
                'Shared': [],
                'BGP-Br': [],
                'BGP-Tr': [],
                'BGP-PE': [],
                'BGP-Rem': [],
                'BGP-Rem-Tr': [],
                'OSPF': [],
                'OSPF-Rem': []
            }
            if len(expMap) > 0:
                rows = self.getMaxSubnet(sp_session)
                for i, row in enumerate(rows):
                    # line starts with digit is route
                    is_route = str(row.strip())[:1].isdigit()
                    if is_route:
                        if not beyond_817:
                            #logging.info("not beyond_817")
                            subnet = row.strip().split(':')
                            # exclude routes learned from nbr_ip itself
                            not_my_route = matched_str not in str(subnet[-1].strip())
                            # exclude subnet of nbr_ip itself
                            sn_not_myself = nbr_ip_address not in ipaddress.ip_network(str(subnet[0].strip()))
                            if not_my_route and sn_not_myself:
                                if is_local and 'local' in subnet[-1] and 'BGP' in subnet[-1]:
                                    subnet_sum['Lcl'].append(subnet[0].strip())
                                elif is_shared and 'learned' in subnet[-1] and 'BGP-' not in subnet[-1] and '(' not in subnet[-1]:
                                    subnet_sum['Shared'].append(subnet[0].strip())
                                elif is_bgp_br and 'BGP-Branch learned' in subnet[-1] and '(' not in subnet[-1]:
                                    subnet_sum['BGP-Br'].append(subnet[0].strip())
                                elif is_bgp_bt and 'BGP-Transit learned' in subnet[-1] and '(' not in subnet[-1]:
                                    subnet_sum['BGP-Tr'].append(subnet[0].strip())
                                elif is_bgp_pe and 'BGP-PE learned' in subnet[-1] and '(' not in subnet[-1]:
                                    subnet_sum['BGP-PE'].append(subnet[0].strip())
                                elif is_bgp_rm and not is_bgp_rt and '(BGP-Branch)' in subnet[-1]:
                                    subnet_sum['BGP-Rem'].append(subnet[0].strip())
                                elif is_bgp_rt and '(BGP-Transit)' in subnet[-1]:
                                    subnet_sum['BGP-Rem-Tr'].append(subnet[0].strip())
                        else:
                            #logging.info("beyond_817")
                            subnet = row.strip().split('   ')
                            # subnet
                            sn_str = subnet[0].strip()
                            # subnet next-hop
                            sn_nh = row.strip().split()[1]
                            # subnet details
                            sd_str = subnet[-1].strip()
                            # Replaced LRN_BGP/BR,LRN_BGP/TR,LRN_BGP/PE with LRN_BGP/IBGP and LRN_BGP/EBGP since <redacted-ip>
                            # Need to convert back so that we can know route type in order to get export routes
                            if beyond_8194 and 'LRN_BGP' in sd_str:
                                rt_peer = re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', sd_str).group()
                                bgp_is_local = 'LRN_BGP/IBGP,' in sd_str or 'LRN_BGP/EBGP,' in sd_str
                                bgp_is_remote = ',LRN_BGP/IBGP' in sd_str or ',LRN_BGP/EBGP' in sd_str
                                if bgp_is_local:
                                    rt_type = bgp_peers_type[str(rt_peer)]
                                    sd_str = sd_str.replace('LRN_BGP/IBGP', "LRN_BGP/%s" % rt_type)
                                    sd_str = sd_str.replace('LRN_BGP/EBGP', "LRN_BGP/%s" % rt_type)
                                elif bgp_is_remote:
                                    rt_peer_orig = self.getSpecificRouteOriginallyPeer(rt_peer, sn_str)
                                    rt_type = bgp_peers_type[str(rt_peer_orig)]
                                    sd_str = sd_str.replace('LRN_BGP/IBGP', "LRN_BGP/%s" % rt_type)
                                    sd_str = sd_str.replace('LRN_BGP/EBGP', "LRN_BGP/%s" % rt_type)
                            # exclude subnet of nbr_ip itself
                            sn_not_myself = nbr_ip_address not in ipaddress.ip_network(str(sn_str))
                            # exclude those subnet with next hop is nbr_ip itself
                            sn_nh_not_nbr_ip = True if sn_nh != nbr_ip else False
                            # exclude those subnet learned from nbr_ip itself
                            sn_not_from_myself = True if (matched_str_2 not in sd_str) else False
                            # check BGP advertised keyword: ADV_ROUTING for <redacted-ip>- or ADV_BGP for <redacted-ip>+
                            is_bgp_adv = ('ADV_ROUTING' in sd_str or 'ADV_BGP' in sd_str)
                            if sn_not_myself and sn_nh_not_nbr_ip and sn_not_from_myself and is_bgp_adv:
                                if is_local and 'LOCAL' in sd_str:
                                    # Configured route with nexthop is the peer ip will NOT be advertised to that peer
                                    cfg_nh = [_f for _f in subnet if _f][1]
                                    if cfg_nh != nbr_ip:
                                        subnet_sum['Lcl'].append(subnet[0].strip())
                                elif is_shared and 'LRN_SPS' in sd_str and 'LRN_BGP' not in sd_str and 'LRN_OSPF' not in sd_str:
                                    subnet_sum['Shared'].append(subnet[0].strip())
                                elif is_bgp_br and 'LRN_BGP/BR' in sd_str and 'LRN_SPS' not in sd_str:
                                    subnet_sum['BGP-Br'].append(subnet[0].strip())
                                elif is_bgp_bt and 'LRN_BGP/TR' in sd_str and 'LRN_SPS' not in sd_str:
                                    subnet_sum['BGP-Tr'].append(subnet[0].strip())
                                elif is_bgp_pe and 'LRN_BGP/PE' in sd_str and 'LRN_SPS' not in sd_str:
                                    subnet_sum['BGP-PE'].append(subnet[0].strip())
                                elif is_bgp_rm and 'LRN_BGP/BR' in sd_str and 'LRN_SPS' in sd_str:
                                    subnet_sum['BGP-Rem'].append(subnet[0].strip())
                                elif is_bgp_rt and 'LRN_BGP/TR' in sd_str and 'LRN_SPS' in sd_str:
                                    subnet_sum['BGP-Rem-Tr'].append(subnet[0].strip())
                                elif is_local_ospf and 'LRN_OSPF' in sd_str and 'LRN_SPS' not in sd_str:
                                    subnet_sum['OSPF'].append(subnet[0].strip())
                                elif is_remote_ospf and 'LRN_OSPF' in sd_str and 'LRN_SPS' in sd_str:
                                    subnet_sum['OSPF-Rem'].append(subnet[0].strip())
            logging.info("bgp_peers_type: %s" % self.bgp_peers_type)
            logging.info("subnet_sum: %s" % subnet_sum)
            logging.info("NBR: %s, Export Map: %s" % (nbr_ip, str(expMap)))
            for key in subnet_sum:
                subnet_ret += subnet_sum[str(key)]
            logging.info("Export Subnet: %s" % str(subnet_ret))
            return subnet_ret

    def getBGPPeersType(self):
        logging.info("Get BGP Peers Type for all SPs")
        self.peers_type = {
            'branch': 'BR',
            'branch-transit': 'TR',
            'pe-router': 'PE'
        }
        if len(self.bgp_peers_type) == 0:
            for i, sp_sess in enumerate(self.sp_sessions):
                #logging.info("Get BGP Peers Type for SP: %s" % i)
                applianceCliToShell(sp_sess)
                output = sp_sess.execute("sc sh run | grep 'remote-as'", timeout=60)
                # DC-ECV:
                # bgp neighbor <redacted-ip> remote-as 101 branch
                # bgp neighbor <redacted-ip> remote-as 102 branch-transit
                # bgp neighbor <redacted-ip> remote-as 103 pe-router
                # Site2-ECV:
                # bgp neighbor <redacted-ip> remote-as 206 branch
                # bgp neighbor <redacted-ip> remote-as 208 branch-transit
                peer_rows = output.splitlines()
                for peer in peer_rows:
                    pr = peer.strip().split(' ')
                    #logging.info("peer: %s" % pr)
                    p_ip = pr[2]
                    p_type = pr[-1]
                    self.bgp_peers_type[str(p_ip)] = self.peers_type[str(p_type)]
                applianceShellToCli(sp_sess)
        logging.info("bgp_peers_type: %s" % self.bgp_peers_type)
        return self.bgp_peers_type

    def getSpecificRouteOriginallyPeer(self, tn_ip, exp_route):
        # self.sp_learned_route_original_source = {
        #     '<redacted-ip>_<redacted-ip>/32': '<redacted-ip>',
        #     '<redacted-ip>_<redacted-ip>/32': '<redacted-ip>'
        # }
        is_route_source_exist = True if len(self.sp_learned_route_original_source) == 0 else False
        tn_ip_from_sp_found = False
        rt_key = '%s_%s' % (exp_route, tn_ip)
        if rt_key in self.sp_learned_route_original_source:
            ret_peer = self.sp_learned_route_original_source[str(rt_key)]
        else:
            for sp, sp_sess in enumerate(self.sp_sessions):
                applianceCliToShell(sp_sess)
                # show system to check if tunnel ip belong to this appliance
                sp_sys = sp_sess.execute("sc sh system | grep 'IP Address'", timeout=60)
                if tn_ip in sp_sys:
                    tn_ip_from_sp_found = True
                    # make sure BGP-Learned routes are from local bgp not remote bgp
                    rt_output = sp_sess.execute("sc sh subnet bgp | grep 'LRN_BGP' | grep 'ADV,'", timeout=60)
                    rt_rows = rt_output.splitlines()
                    for rt_line in rt_rows:
                        rt_dict = [_f for _f in rt_line.strip().split(' ') if _f]
                        rt_ip = rt_dict[0]
                        rt_fr = rt_dict[-2]
                        s_key = '%s_%s' % (rt_ip, tn_ip)
                        s_peer = re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', rt_fr).group()
                        self.sp_learned_route_original_source[str(s_key)] = s_peer
                applianceShellToCli(sp_sess)
                if tn_ip_from_sp_found:
                    break
            ret_peer = self.sp_learned_route_original_source[str(rt_key)]
        if is_route_source_exist:
            logging.info("Identify BGP-Learned routes originally peer/source by tunnel(%s)" % tn_ip)
            logging.info("sp_learned_route_original_source: %s" % self.sp_learned_route_original_source)
        #logging.info("BGP-Learned route(%s) -> From Tunnel(%s) -> Originally Peer(%s)" % (exp_route, tn_ip, ret_peer))
        return ret_peer

    def verifyVRRoutesAdvertisedToSP(self, vr_adv_subnet, sp_subnet):
        ret = False
        if len(vr_adv_subnet) == 0:
            ret = True
        else:
            for vs in vr_adv_subnet:
                route_vs = ipaddress.ip_network(str(vs))
                if vs in sp_subnet:
                    ret = True
                else:
                    ret = False
                    for ss in sp_subnet:
                        # skip the 0.0.0.0/0
                        if ss != ('0.0.0.0/0'):
                            route_ss = ipaddress.ip_network(str(ss))
                            if route_vs.subnet_of(route_ss):
                                ret = True
                                break
                    if ret is False:
                        break
        logging.info("sp_subnet: %s" % sp_subnet)
        logging.info("vr_adv_subnet: %s" % vr_adv_subnet)
        logging.info("verifyVRRoutesAdvertisedToSP: %s" % ret)
        return ret

    def verifySubnetImported(self, vr_subnet, vr_bgp_redistribute, sp_subnet_bgp):
        ret = False
        if len(vr_bgp_redistribute) == 0:
            ret = True
        else:
            for name in vr_bgp_redistribute:
                for vs in vr_subnet[name]:
                    route_vs = ipaddress.ip_network(str(vs))
                    if vs in sp_subnet_bgp:
                        ret = True
                    else:
                        ret = False
                        for ss in sp_subnet_bgp:
                            # skip the 0.0.0.0/0
                            if ss != ('0.0.0.0/0'):
                                route_ss = ipaddress.ip_network(str(ss))
                                if route_vs.subnet_of(route_ss):
                                    ret = True
                                    break
                        if ret is False:
                            break
        return ret

    def verifySubnetExported(self, sp_subnet_export, vr_subnet):
        ret = False
        if len(sp_subnet_export) == 0:
            ret = True
        else:
            for vs in sp_subnet_export:
                route_vs = ipaddress.ip_network(str(vs))
                # '/32' subnet like '<redacted-ip>/32' will be exported to VR as '<redacted-ip>' and subnet '<redacted-ip>/32'
                ip_vs = ipaddress.ip_address(str(vs.split('/')[0]))
                if vs in vr_subnet['bgp']:
                    ret = True
                else:
                    ret = False
                    for name in vr_subnet:
                        if len(vr_subnet[name]) > 0:
                            for ss in vr_subnet[name]:
                                route_ss = ipaddress.ip_network(str(ss))
                                if ip_vs in route_ss or route_vs.subnet_of(route_ss):
                                    ret = True
                                    break
                    if ret is False:
                        break
        return ret

    def verifySubnetNotExported(self, sp_subnet_export, vr_bgp_subnet):
        ret = True
        if len(sp_subnet_export) == 0:
            ret = True
        else:
            for vs in sp_subnet_export:
                if vs in vr_bgp_subnet:
                    ret = False
                    break
        return ret

    def getSubnetLearnedFromRemoteIP(self, sp_session, remote_ip):
        is_821x = compareApplianceVersion(sp_session, (lab_credentials.get('ip_0368')))
        if is_821x:
            subnet_remote = {
                'Shared': [],
                'BGP': [],
                'OSPF': []
            }
            rows = self.getMaxSubnet(sp_session, 'learned')
            if rows:
                for i, row in enumerate(rows):
                    # line starts with digit is route
                    is_route = str(row.strip())[:1].isdigit()
                    matched_str = "LRN_SPS,%s" % remote_ip
                    is_subnet_shared_route = matched_str in row.strip()
                    if is_route and is_subnet_shared_route:
                        subnet = row.strip().split()
                        # subnet
                        sn_str = subnet[0].strip()
                        # subnet row
                        sd_str = row.strip()
                        if 'LRN_BGP' in sd_str:
                            subnet_remote['BGP'].append(sn_str)
                        elif 'LRN_OSPF' in sd_str:
                            subnet_remote['OSPF'].append(sn_str)
                        else:
                            subnet_remote['Shared'].append(sn_str)
        else:
            subnet_remote = {
                'Shared': [],
                'BGP-Branch': [],
                'BGP-Transit': [],
                'OSPF': []
            }
            beyond_817 = compareApplianceVersion(sp_session, '8.1.7')
            beyond_8194 = compareApplianceVersion(sp_session, (lab_credentials.get('ip_0359')))
            logging.info("beyond_8194: %s" % beyond_8194)
            bgp_peers_type = self.getBGPPeersType() if beyond_8194 else {}
            rows = self.getMaxSubnet(sp_session, 'learned')
            if rows:
                for i, row in enumerate(rows):
                    if not beyond_817:
                        # line starts with digit is route
                        is_route = str(row.strip())[:1].isdigit()
                        matched_str = "learned from %s" % remote_ip
                        if is_route and matched_str in row.strip():
                            subnet = row.strip().split(':')
                            metric = int(subnet[1].split()[0])
                            if '(BGP-Branch)' in subnet[-1] and metric != 50:
                                subnet_remote['BGP-Branch'].append(subnet[0].strip())
                            elif '(BGP-Transit)' in subnet[-1] and metric != 50:
                                subnet_remote['BGP-Transit'].append(subnet[0].strip())
                            else:
                                subnet_remote['Shared'].append(subnet[0].strip())
                    else:
                        # line starts with digit is route
                        is_route = str(row.strip())[:1].isdigit()
                        matched_str = "LRN_SPS,%s" % remote_ip
                        is_subnet_shared_route = matched_str in row.strip()
                        if is_route and is_subnet_shared_route:
                            subnet = row.strip().split('   ')
                            # subnet
                            sn_str = subnet[0].strip()
                            # subnet details
                            sd_str = subnet[-1].strip()
                            # Replaced LRN_BGP/BR,LRN_BGP/TR,LRN_BGP/PE with LRN_BGP/IBGP and LRN_BGP/EBGP since <redacted-ip>
                            # Need to convert back so that we can know route type in order to get export routes
                            if beyond_8194 and 'LRN_BGP' in sd_str:
                                rt_peer = re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', sd_str).group()
                                rt_peer_orig = self.getSpecificRouteOriginallyPeer(rt_peer, sn_str)
                                rt_type = bgp_peers_type[str(rt_peer_orig)]
                                sd_str = sd_str.replace('LRN_BGP/IBGP', "LRN_BGP/%s" % rt_type)
                                sd_str = sd_str.replace('LRN_BGP/EBGP', "LRN_BGP/%s" % rt_type)
                            # Branch
                            if 'LRN_BGP/BR' in sd_str:
                                subnet_remote['BGP-Branch'].append(sn_str)
                            # Branch-transit
                            elif 'LRN_BGP/TR' in sd_str:
                                subnet_remote['BGP-Transit'].append(sn_str)
                            # Branch-transit
                            elif 'LRN_OSPF' in subnet[-1]:
                                subnet_remote['OSPF'].append(sn_str)
                            else:
                                subnet_remote['Shared'].append(sn_str)
        logging.info("Subnet learned from: %s" % remote_ip)
        logging.info(subnet_remote)
        return subnet_remote

    def getBGPConfig(self, sp_session):
        bgp_cfg = []
        run_cfg = sp_session.execute("sh run")
        rows = run_cfg.split('\r\n')
        for row in rows:
            if row.strip().startswith('bgp'):
                bgp_cfg.append(row.strip())
        logging.info("bgp_cfg: %s" % bgp_cfg)
        return bgp_cfg

    def getBGPStatus(self, sp_session):
        applianceCliToShell(sp_session)
        ret_bgp = sp_session.execute("sc sh run | egrep 'bgp enable|bgp segment 0 enable' | wc -l", timeout=60)
        #bgp_status = 'enable' if int(ret_bgp) >= 1 else 'disable'
        bgp_status = 'enable' if int(ret_bgp[-1]) >= 1 else 'disable'
        applianceShellToCli(sp_session)
        logging.info("bgp_status: %s" % bgp_status)
        return bgp_status

    def getOSPFStatus(self, sp_session):
        applianceCliToShell(sp_session)
        ret_ospf = sp_session.execute("sc sh run | grep 'ospf enable' | wc -l", timeout=60)
        ospf_status = 'enable' if int(ret_ospf) >= 1 else 'disable'
        applianceShellToCli(sp_session)
        logging.info("ospf_status: %s" % ospf_status)
        return ospf_status

    def getBootVar(self, sp_session):
        bootvar = {
            'partition': [],
            'last': 1,
            'next': 1
        }
        output = sp_session.execute("show bootvar", timeout=60)
        rows = output.split('\r\n')
        for row in rows:
            if row.strip().startswith('VXOA') or row.strip().startswith('ECOS'):
                version = row.strip().split()[1]
                bootvar['partition'].append(version)
            elif row.strip().startswith('Last'):
                bootvar['last'] = int(row.strip().split(':')[1])
            elif row.strip().startswith('Next'):
                bootvar['next'] = int(row.strip().split(':')[1])
        return bootvar

    def getBGPNBRInboundMED(self, sp_session, nbr_ip, user_subnet):
        beyond_817 = compareApplianceVersion(sp_session, '8.1.7')
        rows = self.getMaxSubnet(sp_session, 'bgp')
        act_med = 0
        if rows:
            for i, row in enumerate(rows):
                if not beyond_817:
                    # line starts with digit is route
                    is_route = str(row.strip())[:1].isdigit()
                    matched_str = "learned from %s" % nbr_ip
                    if is_route and row.strip().startswith(user_subnet) and matched_str in row.strip():
                        act_med = int(row.split(":")[1].split()[0])
                        logging.info("NBR: %s, Matched: %s" % (nbr_ip,row))
                        break
                else:
                    # line starts with digit is route
                    is_route = str(row.strip())[:1].isdigit()
                    matched_str = "%s ADV" % nbr_ip
                    if is_route and row.strip().startswith(user_subnet) and matched_str in row.strip():
                        act_med = int(list([_f for _f in row.strip().split(' ') if _f])[2])
                        logging.info("NBR: %s, Matched: %s" % (nbr_ip, row))
                        break
        logging.info("act_med: %d" % act_med)
        return act_med

    def verifyBGPRoutePrefered(self, sp_session, user_subnet, nbr_ip):
        rows = self.getMaxSubnet(sp_session, 'bgp')
        prefer_nbr = False
        if rows:
            for i, row in enumerate(rows):
                # line starts with digit is route
                is_route = str(row.strip())[:1].isdigit()
                if is_route:
                    if row.strip().startswith(user_subnet) and str(nbr_ip) in row.strip():
                        prefer_nbr = True
                        logging.info("Matched: %s" % row)
                        break
        logging.info("BGP learned subnet: %s, Prefer nbr: %s, Expected: %s" % (user_subnet, nbr_ip, prefer_nbr))
        return prefer_nbr

    def getBGPPeerTimers(self, sp_session, nbr_ip):
        # beyond_82 = compareApplianceVersion(sp_session, '8.2')
        output = self.getBGPInfo(sp_session, 'neighbors')
        nbr_timer = {
            'nbr': nbr_ip,
            'act': {
                'ka': 0,
                'ht': 0
            },
            'cfg': {
                'ka': 0,
                'ht': 0
            }
        }
        rows = output.split("\r\n")
        for num, line in enumerate(rows):
            first_char = line.strip()[:1]
            if first_char.isdigit():
                logging.info("Matched Neighbor: %s" % line)
                nbr_tmp = line.strip().split()
                if nbr_tmp[1] == nbr_ip:
                    # get_nbr_tim_row = (num + 6) if beyond_82 else (num + 5)
                    # below is a better way to check and get timer
                    for i in range(1, 15):
                        if rows[num+i].strip().startswith('Nbr Active'):
                            get_nbr_tim_row = num+i
                            break
                    # Nbr Active/Cfg Keep Alive time: 30/30, Active/Cfg Hold time: 90/90
                    timer_row = rows[get_nbr_tim_row]
                    logging.info("Timer row: %s" % timer_row)
                    timer_tmp = re.findall(r'\d+', timer_row)
                    logging.info("Timer: %s" % timer_tmp)
                    nbr_timer['act']['ka'] = int(timer_tmp[0])
                    nbr_timer['cfg']['ka'] = int(timer_tmp[1])
                    nbr_timer['act']['ht'] = int(timer_tmp[2])
                    nbr_timer['cfg']['ht'] = int(timer_tmp[3])
                    break
        logging.info("SP nbr_timer: %s" % nbr_timer)
        return nbr_timer

    def configBGPPeerTimers(self, sp_session, nbr_ip, timer_hold=90, timer_ka=30):
        sp_session.execute('bgp neighbor %s hold %d' % (nbr_ip, timer_hold))
        sp_session.execute('bgp neighbor %s ka %d' % (nbr_ip, timer_ka))

    def configBGPPeerInputMetric(self, sp_idx, sp_session, nbr_ip, input_metric=70):
        logging.info("Set BGP Peer[%s] inbound metric to be: %s" % (nbr_ip, input_metric))
        is_821x = compareApplianceVersion(sp_session, (lab_credentials.get('ip_0368')))
        if is_821x:
            nbr_rtmap_name = 'bgp_%s_in' % str(nbr_ip).replace('.', '')
            rtmap_inbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sps[sp_idx])
            logging.info("nbr_ip: %s, rtmap_inbound(default): %s" % (nbr_ip, rtmap_inbound))
            for key in rtmap_inbound[str(nbr_rtmap_name)]['prio']:
                rtmap_inbound[str(nbr_rtmap_name)]['prio'][str(key)]['set']['bgp_med'] = input_metric
            logging.info("nbr_ip: %s, rtmap_inbound(modified): %s" % (nbr_ip, rtmap_inbound))
            ret_bgp_in = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, rtmap_inbound, self.sps[sp_idx])
            logging.info("ret_bgp_in: %s" % ret_bgp_in)
        else:
            sp_session.execute('bgp neighbor %s inbound-med %s' % (nbr_ip, input_metric))
        time.sleep(30)

    def getBGPRoutesInputMetric(self, sp_session, nbr_ip, exp_route):
        rows = self.getMaxSubnet(sp_session, 'bgp', loops=3)
        from_nbr = ',%s ADV' % nbr_ip
        exp_metric = 70
        if rows:
            for i, row in enumerate(rows):
                if str(exp_route) in row.strip() and str(from_nbr) in row.strip():
                    sn_tmp = [_f for _f in row.strip().split(' ') if _f]
                    logging.info("BGP-Learned route: %s, Input Metric: %s" % (sn_tmp[0], sn_tmp[2]))
                    exp_metric = int(sn_tmp[2])
                    break
        return exp_metric

    def flapBGPPeerConnection(self, sp_session, nbr_ip, wait_time=30):
        sp_session.execute('bgp neighbor %s disable' % nbr_ip)
        time.sleep(wait_time)
        sp_session.execute('bgp neighbor %s enable' % nbr_ip)
        time.sleep(wait_time)

    def waitUntilTunnelStateToBe(self, sp_session, tunnel_name='', expected_state='Up -'):
        # Up - Active or Up - Idle
        logging.info("Wait until tunnel(%s) state to be(%s)" % (tunnel_name, expected_state))
        expected_state_ret = False
        for i in range(30):
            output = sp_session.execute('sh tunnel %s summary' % tunnel_name)
            if output.count("Up -") >= 1:
                expected_state_ret = True
                break
            time.sleep(10)
        time.sleep(15)
        return expected_state_ret

    def getOSPFExportSubnet(self, sp_idx, sp_session, nbr_ip='', adv_local=1, adv_sps=1, adv_bgp=1):
        logging.info("Get OSPF Export Subnet")
        is_821x = compareApplianceVersion(sp_session, (lab_credentials.get('ip_0368')))
        logging.info("is_821x: %s" % is_821x)
        ospf_adv_routes = {
            'bgp': [],
            'sps': [],
            'cfg': []
        }
        # nbr ip address unicode
        nbr_ip_address = ipaddress.ip_address(str(nbr_ip))
        # user space routing subnet format string
        is_from_myself = 'LRN_OSPF,%s' % nbr_ip
        # All subnet
        rows = self.getMaxSubnet(sp_session)
        if is_821x:
            ret_ospf_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, self.sps[sp_idx])
            logging.info("ret_ospf_out: %s" % ret_ospf_out)
            ospf_rtmap_rules = ret_ospf_out['custom_rtmap_to_ospf']
            logging.info("ospf_rtmap_rules: %s" % ospf_rtmap_rules)
            for i, row in enumerate(rows):
                # row string
                row_str = row.strip()
                # line starts with digit is route
                is_route = str(row_str)[:1].isdigit()
                if is_route:
                    subnet = row_str.split()
                    # subnet
                    sn_str = subnet[0].strip()
                    # subnet details
                    sd_str = subnet[-1].strip()
                    # subnet next-hop
                    sn_nh = subnet[1].strip()
                    # exclude subnet of nbr_ip itself
                    sn_not_myself = nbr_ip_address not in ipaddress.ip_network(str(sn_str))
                    # exclude those subnet with next hop is nbr_ip itself
                    sn_nh_not_nbr_ip = True if sn_nh != nbr_ip else False
                    # exclude those subnet learned from nbr_ip itself
                    sn_not_from_myself = True if (is_from_myself not in sd_str) else False
                    if sn_not_myself and sn_nh_not_nbr_ip and sn_not_from_myself:
                        if 'LRN_BGP' in row_str and 'LRN_SPS' not in row_str:
                            if self.verifySubnetMatchRouteMapRules(sp_session, ospf_rtmap_rules, 'bgp', sn_str):
                                ospf_adv_routes['bgp'].append(subnet[0].strip())
                        elif 'LRN_SPS' in row_str:
                            if self.verifySubnetMatchRouteMapRules(sp_session, ospf_rtmap_rules, 'subshare', sn_str):
                                ospf_adv_routes['sps'].append(subnet[0].strip())
                        elif 'LOCAL' in row_str:
                            if self.verifySubnetMatchRouteMapRules(sp_session, ospf_rtmap_rules, 'local', sn_str):
                                ospf_adv_routes['cfg'].append(subnet[0].strip())
        else:
            for i, row in enumerate(rows):
                # row string
                row_str = row.strip()
                # line starts with digit is route
                is_route = str(row_str)[:1].isdigit()
                if is_route:
                    subnet = row_str.split()
                    # subnet
                    sn_str = subnet[0].strip()
                    # subnet details
                    sd_str = subnet[-1].strip()
                    # subnet next-hop
                    sn_nh = subnet[1].strip()
                    # exclude subnet of nbr_ip itself
                    sn_not_myself = nbr_ip_address not in ipaddress.ip_network(str(sn_str))
                    # exclude those subnet with next hop is nbr_ip itself
                    sn_nh_not_nbr_ip = True if sn_nh != nbr_ip else False
                    # exclude those subnet learned from nbr_ip itself
                    sn_not_from_myself = True if (is_from_myself not in sd_str) else False
                    # check BGP advertised keyword: ADV_ROUTING for <redacted-ip>- or ADV_BGP for <redacted-ip>+
                    is_ospf_adv = ('ADV_ROUTING' in row_str or 'ADV_OSPF' in row_str)
                    if sn_not_myself and sn_nh_not_nbr_ip and sn_not_from_myself and is_ospf_adv:
                        if 'LRN_BGP' in row_str and 'LRN_SPS' not in row_str:
                            if adv_bgp == 1:
                                ospf_adv_routes['bgp'].append(subnet[0].strip())
                        elif 'LRN_SPS' in row_str:
                            if adv_sps == 1:
                                ospf_adv_routes['sps'].append(subnet[0].strip())
                        elif 'LOCAL' in row_str:
                            if adv_local == 1:
                                ospf_adv_routes['cfg'].append(subnet[0].strip())
        logging.info("OSPF Export Routes: %s" % str(ospf_adv_routes))
        return ospf_adv_routes

    def getLearnedRoutes(self, sp_session, subnet_type='bgp', ret_type='both'):
        logging.info("getLearnedRoutes, subnet_type: %s, ret_type: %s" % (subnet_type, ret_type))
        beyond_817 = compareApplianceVersion(sp_session, '8.1.7')
        sp_learned_routes = {
            'local_bgp': [],
            'remote_bgp': [],
            'local_ospf': [],
            'remote_ospf': []
        }
        rows = self.getMaxSubnet(sp_session, subnet_type)
        if rows:
            for i, row in enumerate(rows):
                subnet = row.strip().split(' ') if beyond_817 else row.strip().split(':')
                is_subnet = True if subnet[0][:1].isdigit() else False
                # Skip 0.0.0.0/0 AUTO subnet
                is_full_zero_network = False if (subnet[0] == ('0.0.0.0/0') and 'AUTO' in subnet) else True
                if is_subnet and is_full_zero_network:
                    if subnet_type=='bgp':
                        if 'LRN_SPS' in row.strip():
                            sp_learned_routes['remote_bgp'].append(subnet[0].strip())
                        else:
                            sp_learned_routes['local_bgp'].append(subnet[0].strip())
                    elif subnet_type=='ospf':
                        if 'LRN_SPS' in row.strip():
                            sp_learned_routes['remote_ospf'].append(subnet[0].strip())
                        else:
                            sp_learned_routes['local_ospf'].append(subnet[0].strip())
        logging.info("sp_learned_routes: %s" % sp_learned_routes)
        if ret_type=='local_bgp':
            return sp_learned_routes['local_bgp']
        elif ret_type=='remote_bgp':
            return sp_learned_routes['remote_bgp']
        elif ret_type=='local_ospf':
            return sp_learned_routes['local_ospf']
        elif ret_type=='remote_ospf':
            return sp_learned_routes['remote_ospf']
        else:
            return sp_learned_routes

    def getOSPFLearnedRoutes(self, sp_session, ret_type='both', filter_tag=0):
        ospf_learned_routes = {
            'local_ospf': [],
            'remote_ospf': []
        }
        ret = []
        rows = self.getMaxSubnet(sp_session, 'ospf')
        if rows:
            for i, row in enumerate(rows):
                subnet = [_f for _f in row.strip().split(' ') if _f]
                is_subnet = True if subnet[0][:1].isdigit() else False
                # Skip 0.0.0.0/0 AUTO subnet
                is_full_zero_network = False if (subnet[0] == ('0.0.0.0/0') and 'AUTO' in subnet) else True
                if is_subnet and is_full_zero_network:
                    # Filter Tag
                    if (filter_tag == 0) or (filter_tag != 0 and filter_tag == int(subnet[4])):
                        if 'LRN_SPS' in row.strip():
                            ospf_learned_routes['remote_ospf'].append(subnet[0].strip())
                        else:
                            ospf_learned_routes['local_ospf'].append(subnet[0].strip())
        logging.info("getOSPFLearnedRoutes, ret_type: %s" % ret_type)
        logging.info("ospf_learned_routes: %s" % ospf_learned_routes)
        if ret_type == 'local_ospf':
            ret = ospf_learned_routes['local_ospf']
        elif ret_type == 'remote_ospf':
            ret = ospf_learned_routes['remote_ospf']
        else:
            ret = ospf_learned_routes['local_ospf'] + ospf_learned_routes['remote_ospf']
        logging.info("filter_tag: %s, ret: %s" % (filter_tag, ret))
        return ret

    def verifyTagBGPCommunities(self, sp_session, exp_route='', exp_comm='', exp_tagged=True):
        exp_comm = str(exp_comm).replace(' ,', ',')
        logging.info("verifyTagBGPCommunities, exp_route: %s, exp_comm: %s" % (exp_route, exp_comm))
        exp_subnet_learned = []
        applianceCliToShell(sp_session)
        for num in range(1, 31):
            logging.info("Loop %d/30 time to check and get the expected route on remote SP" % num)
            ret_out_1 = sp_session.execute("sc sh subnet | grep '%s'" % exp_route)
            if len(ret_out_1) >= 1:
                exp_subnet_learned = ret_out_1.strip().replace(' ,', ',').split()
                logging.info("Found expected route: %s" % exp_subnet_learned)
                break
            else:
                time.sleep(10)
        applianceShellToCli(sp_session)
        act_tagged = False
        if len(exp_subnet_learned) > 0:
            if (exp_tagged is True) and str(exp_comm) in exp_subnet_learned[4]:
                act_tagged = True
            elif (exp_tagged is False) and str(exp_comm) not in exp_subnet_learned[4]:
                act_tagged = False
        logging.info("verifyTagBGPCommunities, exp_tagged: %s, act_tagged: %s" % (exp_tagged, act_tagged))
        return True if act_tagged == exp_tagged else False

    def verifyIncludeBGPLocalASN(self, sp_session, exp_route='', exp_asn='', exp_include=True):
        exp_asn = str(exp_asn).replace(' ,', ',')
        logging.info("verifyIncludeBGPLocalASN, exp_route: %s, exp_asn: %s" % (exp_route, exp_asn))
        exp_subnet_learned = []
        applianceCliToShell(sp_session)
        for num in range(1, 31):
            logging.info("Loop %d/30 time to check and get the expected route on remote SP" % num)
            ret_out_2 = sp_session.execute("sc sh subnet | grep '%s'" % exp_route)
            if len(ret_out_2) >= 1:
                exp_subnet_learned = ret_out_2.strip().replace(' ,', ',').split()
                logging.info("Found expected route: %s" % exp_subnet_learned)
                break
            else:
                time.sleep(10)
        applianceShellToCli(sp_session)
        act_include = False
        if len(exp_subnet_learned) > 0:
            subnet = [_f for _f in exp_subnet_learned if _f]
            logging.info("Subnet: %s" % subnet)
            # subnet shared from remote Static
            if 'LRN_' in subnet[-1]:
                if (exp_include is True) and (str(exp_asn) in subnet[-2]):
                    act_include = True
                elif (exp_include is False) and (str(exp_asn) not in subnet[-2]):
                    act_include = False
            # subnet shared from remote bgp/ospf
            elif 'LRN_' in subnet[-2]:
                if (exp_include is True) and (str(exp_asn) in subnet[-3]):
                    act_include = True
                elif (exp_include is False) and (str(exp_asn) not in subnet[-3]):
                    act_include = False
        logging.info("verifyIncludeBGPLocalASN, exp_include: %s, act_include: %s" % (exp_include, act_include))
        return True if exp_include == act_include else False

    def verifyExpectedRouteASPath(self, sp_session, exp_route='', exp_asn=''):
        exp_asn = str(exp_asn).replace(' ,', ',')
        logging.info("verifyExpectedRouteASPath, exp_route: %s" % exp_route)
        ret_asn = ''
        applianceCliToShell(sp_session)
        for num in range(1, 31):
            logging.info("Loop %d/30 time to check and get the expected route on remote SP" % num)
            ret_route = sp_session.execute("sc sh subnet| grep '%s'" % exp_route)
            if len(ret_route) >= 1:
                ret_rows = ret_route.strip().replace(' ,', ',').split()
                logging.info("Found expected route: %s" % ret_route.strip())
                ret_asn = ret_rows[-3] if 'LRN_' in ret_rows[-2] else ret_rows[-2]
                break
            else:
                time.sleep(10)
        applianceShellToCli(sp_session)
        logging.info("exp_asn: %s, ret_asn: %s" % (exp_asn, ret_asn))
        return True if str(exp_asn).replace(' ', '') == str(ret_asn).replace(' ', '') else False
