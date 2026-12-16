import sys
from typing import Callable, Any, TypeVar, NamedTuple
from math import floor
from itertools import count

import module_ as module_
import _dafny as _dafny
import System_ as System_

# Module: module_

class default__:
    def  __init__(self):
        pass

    @staticmethod
    def Level(s, sk):
        if (sk) in ((s).level):
            return ((s).level)[sk]
        elif True:
            return 0

    @staticmethod
    def Qual(s, sk):
        if (sk) in ((s).qual):
            return ((s).qual)[sk]
        elif True:
            return 0

    @staticmethod
    def UQual(s, sk):
        if (sk) in ((s).unpromptedQual):
            return ((s).unpromptedQual)[sk]
        elif True:
            return 0

    @staticmethod
    def TQual(s, sk):
        if (sk) in ((s).totalQual):
            return ((s).totalQual)[sk]
        elif True:
            return 0

    @staticmethod
    def EdgeQ(s, sk):
        if (sk) in ((s).edgeQual):
            return ((s).edgeQual)[sk]
        elif True:
            return False

    @staticmethod
    def Att(s, k):
        if (k) in ((s).attempts):
            return ((s).attempts)[k]
        elif True:
            return 0

    @staticmethod
    def Rung(s, k):
        if (k) in ((s).lastRung):
            return ((s).lastRung)[k]
        elif True:
            return 0

    @staticmethod
    def Failed(s, k):
        if (k) in ((s).failed):
            return ((s).failed)[k]
        elif True:
            return 0

    @staticmethod
    def BenchOK(s, ss):
        return (((ss) in ((s).benchSeen)) and ((ss) in ((s).benchValid))) and (((s).benchValid)[ss])

    @staticmethod
    def Qualifying(s, e):
        return ((((e).correct) and ((((e).skill, (e).session)) not in ((s).taught))) and ((not((e).benchmark)) or (default__.BenchOK(s, (e).session)))) and (((((e).skill, (e).session)) not in ((s).visualized)) or ((e).isFresh))

    @staticmethod
    def Init(firstTry):
        return State_State(_dafny.Map({}), _dafny.Map({}), _dafny.Map({}), _dafny.Map({}), _dafny.Map({}), _dafny.Set({}), _dafny.Set({}), _dafny.Map({}), _dafny.Map({}), _dafny.Map({}), _dafny.Map({}), _dafny.Map({}), _dafny.Set({}), firstTry)

    @staticmethod
    def Apply(s, e):
        pat_let_tv0_ = s
        pat_let_tv1_ = s
        pat_let_tv2_ = s
        pat_let_tv3_ = s
        pat_let_tv4_ = s
        source0_ = e
        if True:
            if source0_.is_Attempt:
                d_0_sk_ = source0_.skill
                d_1_ss_ = source0_.session
                d_2_correct_ = source0_.correct
                d_3_unprompted_ = source0_.unprompted
                d_4_edge_ = source0_.edge
                d_5_bench_ = source0_.benchmark
                d_6_fr_ = source0_.isFresh
                def iife0_(_pat_let0_0):
                    def iife1_(d_8_dt__update__tmp_h0_):
                        def iife2_(_pat_let1_0):
                            def iife3_(d_9_dt__update_hfailed_h0_):
                                def iife4_(_pat_let2_0):
                                    def iife5_(d_10_dt__update_hattempts_h0_):
                                        return State_State((d_8_dt__update__tmp_h0_).level, (d_8_dt__update__tmp_h0_).qual, (d_8_dt__update__tmp_h0_).unpromptedQual, (d_8_dt__update__tmp_h0_).edgeQual, (d_8_dt__update__tmp_h0_).totalQual, (d_8_dt__update__tmp_h0_).taught, (d_8_dt__update__tmp_h0_).benchSeen, (d_8_dt__update__tmp_h0_).benchValid, d_10_dt__update_hattempts_h0_, (d_8_dt__update__tmp_h0_).lastRung, (d_8_dt__update__tmp_h0_).mistakes, d_9_dt__update_hfailed_h0_, (d_8_dt__update__tmp_h0_).visualized, (d_8_dt__update__tmp_h0_).firstTry)
                                    return iife5_(_pat_let2_0)
                                return iife4_(((pat_let_tv3_).attempts).set((d_0_sk_, d_1_ss_), (default__.Att(pat_let_tv4_, (d_0_sk_, d_1_ss_))) + (1)))
                            return iife3_(_pat_let1_0)
                        return iife2_(((pat_let_tv0_).failed if d_2_correct_ else ((pat_let_tv1_).failed).set((d_0_sk_, d_1_ss_), (default__.Failed(pat_let_tv2_, (d_0_sk_, d_1_ss_))) + (1))))
                    return iife1_(_pat_let0_0)
                d_7_s1_ = iife0_(s)
                if default__.Qualifying(s, e):
                    d_11_dt__update__tmp_h1_ = d_7_s1_
                    d_12_dt__update_hedgeQual_h0_ = (((d_7_s1_).edgeQual).set(d_0_sk_, True) if d_4_edge_ else (d_7_s1_).edgeQual)
                    d_13_dt__update_hunpromptedQual_h0_ = (((d_7_s1_).unpromptedQual).set(d_0_sk_, (default__.UQual(d_7_s1_, d_0_sk_)) + (1)) if d_3_unprompted_ else (d_7_s1_).unpromptedQual)
                    d_14_dt__update_htotalQual_h0_ = ((d_7_s1_).totalQual).set(d_0_sk_, (default__.TQual(d_7_s1_, d_0_sk_)) + (1))
                    d_15_dt__update_hqual_h0_ = ((d_7_s1_).qual).set(d_0_sk_, (default__.Qual(d_7_s1_, d_0_sk_)) + (1))
                    return State_State((d_11_dt__update__tmp_h1_).level, d_15_dt__update_hqual_h0_, d_13_dt__update_hunpromptedQual_h0_, d_12_dt__update_hedgeQual_h0_, d_14_dt__update_htotalQual_h0_, (d_11_dt__update__tmp_h1_).taught, (d_11_dt__update__tmp_h1_).benchSeen, (d_11_dt__update__tmp_h1_).benchValid, (d_11_dt__update__tmp_h1_).attempts, (d_11_dt__update__tmp_h1_).lastRung, (d_11_dt__update__tmp_h1_).mistakes, (d_11_dt__update__tmp_h1_).failed, (d_11_dt__update__tmp_h1_).visualized, (d_11_dt__update__tmp_h1_).firstTry)
                elif True:
                    return d_7_s1_
        if True:
            if source0_.is_Visualize:
                d_16_sk_ = source0_.skill
                d_17_ss_ = source0_.session
                if (default__.Failed(s, (d_16_sk_, d_17_ss_))) >= (2):
                    d_18_dt__update__tmp_h2_ = s
                    d_19_dt__update_hlastRung_h0_ = ((s).lastRung).set((d_16_sk_, d_17_ss_), 0)
                    d_20_dt__update_hvisualized_h0_ = ((s).visualized) | (_dafny.Set({(d_16_sk_, d_17_ss_)}))
                    return State_State((d_18_dt__update__tmp_h2_).level, (d_18_dt__update__tmp_h2_).qual, (d_18_dt__update__tmp_h2_).unpromptedQual, (d_18_dt__update__tmp_h2_).edgeQual, (d_18_dt__update__tmp_h2_).totalQual, (d_18_dt__update__tmp_h2_).taught, (d_18_dt__update__tmp_h2_).benchSeen, (d_18_dt__update__tmp_h2_).benchValid, (d_18_dt__update__tmp_h2_).attempts, d_19_dt__update_hlastRung_h0_, (d_18_dt__update__tmp_h2_).mistakes, (d_18_dt__update__tmp_h2_).failed, d_20_dt__update_hvisualized_h0_, (d_18_dt__update__tmp_h2_).firstTry)
                elif True:
                    return s
        if True:
            if source0_.is_Teach:
                d_21_sk_ = source0_.skill
                d_22_ss_ = source0_.session
                d_23_dt__update__tmp_h3_ = s
                d_24_dt__update_htaught_h0_ = ((s).taught) | (_dafny.Set({(d_21_sk_, d_22_ss_)}))
                return State_State((d_23_dt__update__tmp_h3_).level, (d_23_dt__update__tmp_h3_).qual, (d_23_dt__update__tmp_h3_).unpromptedQual, (d_23_dt__update__tmp_h3_).edgeQual, (d_23_dt__update__tmp_h3_).totalQual, d_24_dt__update_htaught_h0_, (d_23_dt__update__tmp_h3_).benchSeen, (d_23_dt__update__tmp_h3_).benchValid, (d_23_dt__update__tmp_h3_).attempts, (d_23_dt__update__tmp_h3_).lastRung, (d_23_dt__update__tmp_h3_).mistakes, (d_23_dt__update__tmp_h3_).failed, (d_23_dt__update__tmp_h3_).visualized, (d_23_dt__update__tmp_h3_).firstTry)
        if True:
            if source0_.is_Benchmark:
                d_25_ss_ = source0_.session
                d_26_valid_ = source0_.valid
                d_27_dt__update__tmp_h4_ = s
                d_28_dt__update_hbenchValid_h0_ = ((s).benchValid).set(d_25_ss_, d_26_valid_)
                d_29_dt__update_hbenchSeen_h0_ = ((s).benchSeen) | (_dafny.Set({d_25_ss_}))
                return State_State((d_27_dt__update__tmp_h4_).level, (d_27_dt__update__tmp_h4_).qual, (d_27_dt__update__tmp_h4_).unpromptedQual, (d_27_dt__update__tmp_h4_).edgeQual, (d_27_dt__update__tmp_h4_).totalQual, (d_27_dt__update__tmp_h4_).taught, d_29_dt__update_hbenchSeen_h0_, d_28_dt__update_hbenchValid_h0_, (d_27_dt__update__tmp_h4_).attempts, (d_27_dt__update__tmp_h4_).lastRung, (d_27_dt__update__tmp_h4_).mistakes, (d_27_dt__update__tmp_h4_).failed, (d_27_dt__update__tmp_h4_).visualized, (d_27_dt__update__tmp_h4_).firstTry)
        if True:
            if source0_.is_HintEv:
                d_30_sk_ = source0_.skill
                d_31_ss_ = source0_.session
                d_32_r_ = source0_.rung
                d_33_cur_ = default__.Rung(s, (d_30_sk_, d_31_ss_))
                if ((((1) <= (d_32_r_)) and ((d_32_r_) <= (3))) and (((d_32_r_) == (d_33_cur_)) or ((d_32_r_) == ((d_33_cur_) + (1))))) and (((d_32_r_) < (3)) or ((default__.Att(s, (d_30_sk_, d_31_ss_))) >= (2))):
                    d_34_dt__update__tmp_h5_ = s
                    d_35_dt__update_hlastRung_h1_ = ((s).lastRung).set((d_30_sk_, d_31_ss_), d_32_r_)
                    return State_State((d_34_dt__update__tmp_h5_).level, (d_34_dt__update__tmp_h5_).qual, (d_34_dt__update__tmp_h5_).unpromptedQual, (d_34_dt__update__tmp_h5_).edgeQual, (d_34_dt__update__tmp_h5_).totalQual, (d_34_dt__update__tmp_h5_).taught, (d_34_dt__update__tmp_h5_).benchSeen, (d_34_dt__update__tmp_h5_).benchValid, (d_34_dt__update__tmp_h5_).attempts, d_35_dt__update_hlastRung_h1_, (d_34_dt__update__tmp_h5_).mistakes, (d_34_dt__update__tmp_h5_).failed, (d_34_dt__update__tmp_h5_).visualized, (d_34_dt__update__tmp_h5_).firstTry)
                elif True:
                    return s
        if True:
            if source0_.is_Raise:
                d_36_sk_ = source0_.skill
                d_37_ss_ = source0_.session
                if ((((default__.Qual(s, d_36_sk_)) >= (2)) and ((default__.UQual(s, d_36_sk_)) >= (1))) and ((default__.Level(s, d_36_sk_)) < (5))) and ((((default__.Level(s, d_36_sk_)) + (1)) < (5)) or (default__.EdgeQ(s, d_36_sk_))):
                    d_38_dt__update__tmp_h6_ = s
                    d_39_dt__update_hedgeQual_h1_ = ((s).edgeQual).set(d_36_sk_, False)
                    d_40_dt__update_hunpromptedQual_h1_ = ((s).unpromptedQual).set(d_36_sk_, 0)
                    d_41_dt__update_hqual_h1_ = ((s).qual).set(d_36_sk_, 0)
                    d_42_dt__update_hlevel_h0_ = ((s).level).set(d_36_sk_, (default__.Level(s, d_36_sk_)) + (1))
                    return State_State(d_42_dt__update_hlevel_h0_, d_41_dt__update_hqual_h1_, d_40_dt__update_hunpromptedQual_h1_, d_39_dt__update_hedgeQual_h1_, (d_38_dt__update__tmp_h6_).totalQual, (d_38_dt__update__tmp_h6_).taught, (d_38_dt__update__tmp_h6_).benchSeen, (d_38_dt__update__tmp_h6_).benchValid, (d_38_dt__update__tmp_h6_).attempts, (d_38_dt__update__tmp_h6_).lastRung, (d_38_dt__update__tmp_h6_).mistakes, (d_38_dt__update__tmp_h6_).failed, (d_38_dt__update__tmp_h6_).visualized, (d_38_dt__update__tmp_h6_).firstTry)
                elif True:
                    return s
        if True:
            if source0_.is_Lower:
                d_43_sk_ = source0_.skill
                d_44_ss_ = source0_.session
                if (default__.Level(s, d_43_sk_)) > (0):
                    d_45_dt__update__tmp_h7_ = s
                    d_46_dt__update_hlevel_h1_ = ((s).level).set(d_43_sk_, (default__.Level(s, d_43_sk_)) - (1))
                    return State_State(d_46_dt__update_hlevel_h1_, (d_45_dt__update__tmp_h7_).qual, (d_45_dt__update__tmp_h7_).unpromptedQual, (d_45_dt__update__tmp_h7_).edgeQual, (d_45_dt__update__tmp_h7_).totalQual, (d_45_dt__update__tmp_h7_).taught, (d_45_dt__update__tmp_h7_).benchSeen, (d_45_dt__update__tmp_h7_).benchValid, (d_45_dt__update__tmp_h7_).attempts, (d_45_dt__update__tmp_h7_).lastRung, (d_45_dt__update__tmp_h7_).mistakes, (d_45_dt__update__tmp_h7_).failed, (d_45_dt__update__tmp_h7_).visualized, (d_45_dt__update__tmp_h7_).firstTry)
                elif True:
                    return s
        if True:
            if source0_.is_MistakeOpen:
                d_47_id_ = source0_.id_
                d_48_sk_ = source0_.skill
                d_49_ss_ = source0_.session
                d_50_setting_ = source0_.setting
                d_51_cw_ = source0_.confidentWrong
                d_52_hasConf_ = source0_.hasConf
                d_53_confHigh_ = source0_.confHigh
                if ((d_47_id_) not in ((s).mistakes)) and ((not(d_51_cw_)) or ((d_52_hasConf_) and (d_53_confHigh_))):
                    d_54_dt__update__tmp_h8_ = s
                    d_55_dt__update_hmistakes_h0_ = ((s).mistakes).set(d_47_id_, MInfo_MInfo(d_48_sk_, d_49_ss_, d_50_setting_, False, False, 0, _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, ""))))
                    return State_State((d_54_dt__update__tmp_h8_).level, (d_54_dt__update__tmp_h8_).qual, (d_54_dt__update__tmp_h8_).unpromptedQual, (d_54_dt__update__tmp_h8_).edgeQual, (d_54_dt__update__tmp_h8_).totalQual, (d_54_dt__update__tmp_h8_).taught, (d_54_dt__update__tmp_h8_).benchSeen, (d_54_dt__update__tmp_h8_).benchValid, (d_54_dt__update__tmp_h8_).attempts, (d_54_dt__update__tmp_h8_).lastRung, d_55_dt__update_hmistakes_h0_, (d_54_dt__update__tmp_h8_).failed, (d_54_dt__update__tmp_h8_).visualized, (d_54_dt__update__tmp_h8_).firstTry)
                elif True:
                    return s
        if True:
            if source0_.is_Retest:
                d_56_id_ = source0_.id_
                d_57_ss_ = source0_.session
                d_58_setting_ = source0_.setting
                d_59_outcome_ = source0_.outcome
                if (((((d_56_id_) in ((s).mistakes)) and (not((((s).mistakes)[d_56_id_]).cleared))) and ((d_59_outcome_) == (Outcome_Caught()))) and ((d_57_ss_) > ((((s).mistakes)[d_56_id_]).openSession))) and ((d_58_setting_) != ((((s).mistakes)[d_56_id_]).setting)):
                    d_60_m_ = ((s).mistakes)[d_56_id_]
                    d_61_dt__update__tmp_h9_ = s
                    def iife6_(_pat_let3_0):
                        def iife7_(d_63_dt__update__tmp_h10_):
                            def iife8_(_pat_let4_0):
                                def iife9_(d_64_dt__update_hwitSetting_h0_):
                                    def iife10_(_pat_let5_0):
                                        def iife11_(d_65_dt__update_hwitSession_h0_):
                                            def iife12_(_pat_let6_0):
                                                def iife13_(d_66_dt__update_hhasWitness_h0_):
                                                    return MInfo_MInfo((d_63_dt__update__tmp_h10_).skill, (d_63_dt__update__tmp_h10_).openSession, (d_63_dt__update__tmp_h10_).setting, (d_63_dt__update__tmp_h10_).cleared, d_66_dt__update_hhasWitness_h0_, d_65_dt__update_hwitSession_h0_, d_64_dt__update_hwitSetting_h0_)
                                                return iife13_(_pat_let6_0)
                                            return iife12_(True)
                                        return iife11_(_pat_let5_0)
                                    return iife10_(d_57_ss_)
                                return iife9_(_pat_let4_0)
                            return iife8_(d_58_setting_)
                        return iife7_(_pat_let3_0)
                    d_62_dt__update_hmistakes_h1_ = ((s).mistakes).set(d_56_id_, iife6_(d_60_m_))
                    return State_State((d_61_dt__update__tmp_h9_).level, (d_61_dt__update__tmp_h9_).qual, (d_61_dt__update__tmp_h9_).unpromptedQual, (d_61_dt__update__tmp_h9_).edgeQual, (d_61_dt__update__tmp_h9_).totalQual, (d_61_dt__update__tmp_h9_).taught, (d_61_dt__update__tmp_h9_).benchSeen, (d_61_dt__update__tmp_h9_).benchValid, (d_61_dt__update__tmp_h9_).attempts, (d_61_dt__update__tmp_h9_).lastRung, d_62_dt__update_hmistakes_h1_, (d_61_dt__update__tmp_h9_).failed, (d_61_dt__update__tmp_h9_).visualized, (d_61_dt__update__tmp_h9_).firstTry)
                elif True:
                    return s
        if True:
            d_67_id_ = source0_.id_
            d_68_ss_ = source0_.session
            if (((d_67_id_) in ((s).mistakes)) and ((((s).mistakes)[d_67_id_]).hasWitness)) and (not((((s).mistakes)[d_67_id_]).cleared)):
                d_69_m_ = ((s).mistakes)[d_67_id_]
                d_70_dt__update__tmp_h11_ = s
                def iife14_(_pat_let7_0):
                    def iife15_(d_72_dt__update__tmp_h12_):
                        def iife16_(_pat_let8_0):
                            def iife17_(d_73_dt__update_hcleared_h0_):
                                return MInfo_MInfo((d_72_dt__update__tmp_h12_).skill, (d_72_dt__update__tmp_h12_).openSession, (d_72_dt__update__tmp_h12_).setting, d_73_dt__update_hcleared_h0_, (d_72_dt__update__tmp_h12_).hasWitness, (d_72_dt__update__tmp_h12_).witSession, (d_72_dt__update__tmp_h12_).witSetting)
                            return iife17_(_pat_let8_0)
                        return iife16_(True)
                    return iife15_(_pat_let7_0)
                d_71_dt__update_hmistakes_h2_ = ((s).mistakes).set(d_67_id_, iife14_(d_69_m_))
                return State_State((d_70_dt__update__tmp_h11_).level, (d_70_dt__update__tmp_h11_).qual, (d_70_dt__update__tmp_h11_).unpromptedQual, (d_70_dt__update__tmp_h11_).edgeQual, (d_70_dt__update__tmp_h11_).totalQual, (d_70_dt__update__tmp_h11_).taught, (d_70_dt__update__tmp_h11_).benchSeen, (d_70_dt__update__tmp_h11_).benchValid, (d_70_dt__update__tmp_h11_).attempts, (d_70_dt__update__tmp_h11_).lastRung, d_71_dt__update_hmistakes_h2_, (d_70_dt__update__tmp_h11_).failed, (d_70_dt__update__tmp_h11_).visualized, (d_70_dt__update__tmp_h11_).firstTry)
            elif True:
                return s

    @staticmethod
    def Replay(log, s):
        while True:
            with _dafny.label():
                if (log) == (_dafny.SeqWithoutIsStrInference([])):
                    return s
                elif True:
                    in0_ = _dafny.SeqWithoutIsStrInference((log)[1::])
                    in1_ = default__.Apply(s, (log)[0])
                    log = in0_
                    s = in1_
                    raise _dafny.TailCall()
                break

    @staticmethod
    def Main(noArgsParameter__):
        d_0_ft_: _dafny.Seq
        d_0_ft_ = _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "first-try-content"))
        d_1_s_: State
        d_1_s_ = default__.Replay(_dafny.SeqWithoutIsStrInference([Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, True, True, False, False, False), Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, True, False, False, False, False), Ev_Raise(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1)]), default__.Init(d_0_ft_))
        d_2_s2_: State
        d_2_s2_ = default__.Replay(_dafny.SeqWithoutIsStrInference([Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, True, True, False, False, False), Ev_Raise(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1)]), default__.Init(d_0_ft_))
        d_3_s3_: State
        d_3_s3_ = default__.Replay(_dafny.SeqWithoutIsStrInference([Ev_Teach(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1), Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, True, True, False, False, False), Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, True, True, False, False, False), Ev_Raise(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1)]), default__.Init(d_0_ft_))
        d_4_s4_: State
        d_4_s4_ = default__.Replay(_dafny.SeqWithoutIsStrInference([Ev_MistakeOpen(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "m1")), _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "kitchen")), False, False, False), Ev_Retest(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "m1")), 2, _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "kitchen")), Outcome_Caught()), Ev_MistakeClear(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "m1")), 2)]), default__.Init(d_0_ft_))
        d_5_s5_: State
        d_5_s5_ = default__.Replay(_dafny.SeqWithoutIsStrInference([Ev_MistakeOpen(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "m1")), _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "kitchen")), False, False, False), Ev_Retest(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "m1")), 2, _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "garden")), Outcome_Caught()), Ev_MistakeClear(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "m1")), 2)]), default__.Init(d_0_ft_))
        d_6_s6_: State
        d_6_s6_ = default__.Replay(_dafny.SeqWithoutIsStrInference([Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, False, False, False, False, False), Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, False, False, False, False, False), Ev_HintEv(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, 1), Ev_HintEv(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, 3)]), default__.Init(d_0_ft_))
        d_7_s7_: State
        d_7_s7_ = default__.Replay(_dafny.SeqWithoutIsStrInference([Ev_MistakeOpen(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "m2")), _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "kitchen")), True, False, False)]), default__.Init(d_0_ft_))
        d_8_s8_: State
        d_8_s8_ = default__.Replay(_dafny.SeqWithoutIsStrInference([Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, False, False, False, False, False), Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, True, True, False, False, False), Ev_Visualize(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1)]), default__.Init(d_0_ft_))
        d_9_s9_: State
        d_9_s9_ = default__.Replay(_dafny.SeqWithoutIsStrInference([Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, False, False, False, False, False), Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, False, False, False, False, False), Ev_HintEv(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, 1), Ev_HintEv(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, 2), Ev_Visualize(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1), Ev_HintEv(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, 1)]), default__.Init(d_0_ft_))
        d_10_s10_: State
        d_10_s10_ = default__.Replay(_dafny.SeqWithoutIsStrInference([Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, False, False, False, False, False), Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, False, False, False, False, False), Ev_Visualize(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1), Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, True, True, False, False, False), Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, True, False, False, False, False), Ev_Raise(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1)]), default__.Init(d_0_ft_))
        d_11_s11_: State
        d_11_s11_ = default__.Replay(_dafny.SeqWithoutIsStrInference([Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, False, False, False, False, False), Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, False, False, False, False, False), Ev_Visualize(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1), Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, True, True, False, False, True), Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1, True, False, False, False, True), Ev_Raise(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "A")), 1)]), default__.Init(d_0_ft_))
        _dafny.print((_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "all scenario checks passed\n"))).VerbatimString(False))


class Outcome:
    @_dafny.classproperty
    def AllSingletonConstructors(cls):
        return [Outcome_Caught(), Outcome_Hinted(), Outcome_Missed()]
    @classmethod
    def default(cls, ):
        return lambda: Outcome_Caught()
    def __ne__(self, __o: object) -> bool:
        return not self.__eq__(__o)
    @property
    def is_Caught(self) -> bool:
        return isinstance(self, Outcome_Caught)
    @property
    def is_Hinted(self) -> bool:
        return isinstance(self, Outcome_Hinted)
    @property
    def is_Missed(self) -> bool:
        return isinstance(self, Outcome_Missed)

class Outcome_Caught(Outcome, NamedTuple('Caught', [])):
    def __dafnystr__(self) -> str:
        return f'Outcome.Caught'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Outcome_Caught)
    def __hash__(self) -> int:
        return super().__hash__()

class Outcome_Hinted(Outcome, NamedTuple('Hinted', [])):
    def __dafnystr__(self) -> str:
        return f'Outcome.Hinted'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Outcome_Hinted)
    def __hash__(self) -> int:
        return super().__hash__()

class Outcome_Missed(Outcome, NamedTuple('Missed', [])):
    def __dafnystr__(self) -> str:
        return f'Outcome.Missed'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Outcome_Missed)
    def __hash__(self) -> int:
        return super().__hash__()


class Ev:
    @classmethod
    def default(cls, ):
        return lambda: Ev_Attempt(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "")), int(0), False, False, False, False, False)
    def __ne__(self, __o: object) -> bool:
        return not self.__eq__(__o)
    @property
    def is_Attempt(self) -> bool:
        return isinstance(self, Ev_Attempt)
    @property
    def is_Teach(self) -> bool:
        return isinstance(self, Ev_Teach)
    @property
    def is_HintEv(self) -> bool:
        return isinstance(self, Ev_HintEv)
    @property
    def is_Visualize(self) -> bool:
        return isinstance(self, Ev_Visualize)
    @property
    def is_Raise(self) -> bool:
        return isinstance(self, Ev_Raise)
    @property
    def is_Lower(self) -> bool:
        return isinstance(self, Ev_Lower)
    @property
    def is_MistakeOpen(self) -> bool:
        return isinstance(self, Ev_MistakeOpen)
    @property
    def is_Retest(self) -> bool:
        return isinstance(self, Ev_Retest)
    @property
    def is_MistakeClear(self) -> bool:
        return isinstance(self, Ev_MistakeClear)
    @property
    def is_Benchmark(self) -> bool:
        return isinstance(self, Ev_Benchmark)

class Ev_Attempt(Ev, NamedTuple('Attempt', [('skill', Any), ('session', Any), ('correct', Any), ('unprompted', Any), ('edge', Any), ('benchmark', Any), ('isFresh', Any)])):
    def __dafnystr__(self) -> str:
        return f'Ev.Attempt({self.skill.VerbatimString(True)}, {_dafny.string_of(self.session)}, {_dafny.string_of(self.correct)}, {_dafny.string_of(self.unprompted)}, {_dafny.string_of(self.edge)}, {_dafny.string_of(self.benchmark)}, {_dafny.string_of(self.isFresh)})'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Ev_Attempt) and self.skill == __o.skill and self.session == __o.session and self.correct == __o.correct and self.unprompted == __o.unprompted and self.edge == __o.edge and self.benchmark == __o.benchmark and self.isFresh == __o.isFresh
    def __hash__(self) -> int:
        return super().__hash__()

class Ev_Teach(Ev, NamedTuple('Teach', [('skill', Any), ('session', Any)])):
    def __dafnystr__(self) -> str:
        return f'Ev.Teach({self.skill.VerbatimString(True)}, {_dafny.string_of(self.session)})'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Ev_Teach) and self.skill == __o.skill and self.session == __o.session
    def __hash__(self) -> int:
        return super().__hash__()

class Ev_HintEv(Ev, NamedTuple('HintEv', [('skill', Any), ('session', Any), ('rung', Any)])):
    def __dafnystr__(self) -> str:
        return f'Ev.HintEv({self.skill.VerbatimString(True)}, {_dafny.string_of(self.session)}, {_dafny.string_of(self.rung)})'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Ev_HintEv) and self.skill == __o.skill and self.session == __o.session and self.rung == __o.rung
    def __hash__(self) -> int:
        return super().__hash__()

class Ev_Visualize(Ev, NamedTuple('Visualize', [('skill', Any), ('session', Any)])):
    def __dafnystr__(self) -> str:
        return f'Ev.Visualize({self.skill.VerbatimString(True)}, {_dafny.string_of(self.session)})'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Ev_Visualize) and self.skill == __o.skill and self.session == __o.session
    def __hash__(self) -> int:
        return super().__hash__()

class Ev_Raise(Ev, NamedTuple('Raise', [('skill', Any), ('session', Any)])):
    def __dafnystr__(self) -> str:
        return f'Ev.Raise({self.skill.VerbatimString(True)}, {_dafny.string_of(self.session)})'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Ev_Raise) and self.skill == __o.skill and self.session == __o.session
    def __hash__(self) -> int:
        return super().__hash__()

class Ev_Lower(Ev, NamedTuple('Lower', [('skill', Any), ('session', Any)])):
    def __dafnystr__(self) -> str:
        return f'Ev.Lower({self.skill.VerbatimString(True)}, {_dafny.string_of(self.session)})'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Ev_Lower) and self.skill == __o.skill and self.session == __o.session
    def __hash__(self) -> int:
        return super().__hash__()

class Ev_MistakeOpen(Ev, NamedTuple('MistakeOpen', [('id_', Any), ('skill', Any), ('session', Any), ('setting', Any), ('confidentWrong', Any), ('hasConf', Any), ('confHigh', Any)])):
    def __dafnystr__(self) -> str:
        return f'Ev.MistakeOpen({self.id_.VerbatimString(True)}, {self.skill.VerbatimString(True)}, {_dafny.string_of(self.session)}, {self.setting.VerbatimString(True)}, {_dafny.string_of(self.confidentWrong)}, {_dafny.string_of(self.hasConf)}, {_dafny.string_of(self.confHigh)})'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Ev_MistakeOpen) and self.id_ == __o.id_ and self.skill == __o.skill and self.session == __o.session and self.setting == __o.setting and self.confidentWrong == __o.confidentWrong and self.hasConf == __o.hasConf and self.confHigh == __o.confHigh
    def __hash__(self) -> int:
        return super().__hash__()

class Ev_Retest(Ev, NamedTuple('Retest', [('id_', Any), ('session', Any), ('setting', Any), ('outcome', Any)])):
    def __dafnystr__(self) -> str:
        return f'Ev.Retest({self.id_.VerbatimString(True)}, {_dafny.string_of(self.session)}, {self.setting.VerbatimString(True)}, {_dafny.string_of(self.outcome)})'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Ev_Retest) and self.id_ == __o.id_ and self.session == __o.session and self.setting == __o.setting and self.outcome == __o.outcome
    def __hash__(self) -> int:
        return super().__hash__()

class Ev_MistakeClear(Ev, NamedTuple('MistakeClear', [('id_', Any), ('session', Any)])):
    def __dafnystr__(self) -> str:
        return f'Ev.MistakeClear({self.id_.VerbatimString(True)}, {_dafny.string_of(self.session)})'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Ev_MistakeClear) and self.id_ == __o.id_ and self.session == __o.session
    def __hash__(self) -> int:
        return super().__hash__()

class Ev_Benchmark(Ev, NamedTuple('Benchmark', [('session', Any), ('valid', Any)])):
    def __dafnystr__(self) -> str:
        return f'Ev.Benchmark({_dafny.string_of(self.session)}, {_dafny.string_of(self.valid)})'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, Ev_Benchmark) and self.session == __o.session and self.valid == __o.valid
    def __hash__(self) -> int:
        return super().__hash__()


class MInfo:
    @classmethod
    def default(cls, ):
        return lambda: MInfo_MInfo(_dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "")), int(0), _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "")), False, False, int(0), _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "")))
    def __ne__(self, __o: object) -> bool:
        return not self.__eq__(__o)
    @property
    def is_MInfo(self) -> bool:
        return isinstance(self, MInfo_MInfo)

class MInfo_MInfo(MInfo, NamedTuple('MInfo', [('skill', Any), ('openSession', Any), ('setting', Any), ('cleared', Any), ('hasWitness', Any), ('witSession', Any), ('witSetting', Any)])):
    def __dafnystr__(self) -> str:
        return f'MInfo.MInfo({self.skill.VerbatimString(True)}, {_dafny.string_of(self.openSession)}, {self.setting.VerbatimString(True)}, {_dafny.string_of(self.cleared)}, {_dafny.string_of(self.hasWitness)}, {_dafny.string_of(self.witSession)}, {self.witSetting.VerbatimString(True)})'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, MInfo_MInfo) and self.skill == __o.skill and self.openSession == __o.openSession and self.setting == __o.setting and self.cleared == __o.cleared and self.hasWitness == __o.hasWitness and self.witSession == __o.witSession and self.witSetting == __o.witSetting
    def __hash__(self) -> int:
        return super().__hash__()


class State:
    @classmethod
    def default(cls, ):
        return lambda: State_State(_dafny.Map({}), _dafny.Map({}), _dafny.Map({}), _dafny.Map({}), _dafny.Map({}), _dafny.Set({}), _dafny.Set({}), _dafny.Map({}), _dafny.Map({}), _dafny.Map({}), _dafny.Map({}), _dafny.Map({}), _dafny.Set({}), _dafny.SeqWithoutIsStrInference(map(_dafny.CodePoint, "")))
    def __ne__(self, __o: object) -> bool:
        return not self.__eq__(__o)
    @property
    def is_State(self) -> bool:
        return isinstance(self, State_State)

class State_State(State, NamedTuple('State', [('level', Any), ('qual', Any), ('unpromptedQual', Any), ('edgeQual', Any), ('totalQual', Any), ('taught', Any), ('benchSeen', Any), ('benchValid', Any), ('attempts', Any), ('lastRung', Any), ('mistakes', Any), ('failed', Any), ('visualized', Any), ('firstTry', Any)])):
    def __dafnystr__(self) -> str:
        return f'State.State({_dafny.string_of(self.level)}, {_dafny.string_of(self.qual)}, {_dafny.string_of(self.unpromptedQual)}, {_dafny.string_of(self.edgeQual)}, {_dafny.string_of(self.totalQual)}, {_dafny.string_of(self.taught)}, {_dafny.string_of(self.benchSeen)}, {_dafny.string_of(self.benchValid)}, {_dafny.string_of(self.attempts)}, {_dafny.string_of(self.lastRung)}, {_dafny.string_of(self.mistakes)}, {_dafny.string_of(self.failed)}, {_dafny.string_of(self.visualized)}, {self.firstTry.VerbatimString(True)})'
    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, State_State) and self.level == __o.level and self.qual == __o.qual and self.unpromptedQual == __o.unpromptedQual and self.edgeQual == __o.edgeQual and self.totalQual == __o.totalQual and self.taught == __o.taught and self.benchSeen == __o.benchSeen and self.benchValid == __o.benchValid and self.attempts == __o.attempts and self.lastRung == __o.lastRung and self.mistakes == __o.mistakes and self.failed == __o.failed and self.visualized == __o.visualized and self.firstTry == __o.firstTry
    def __hash__(self) -> int:
        return super().__hash__()

