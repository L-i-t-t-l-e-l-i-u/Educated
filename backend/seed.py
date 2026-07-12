"""Seed script: populate the database with a conic-section assignment (圆锥曲线大题, 8 students).

Usage:
    python seed.py           # seed if DB is empty
    python seed.py --force   # wipe all data and re-seed
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from database import init_db, SessionLocal, Assignment, Question, Student, Submission, Tag

# ══════════════════════════════════════════════════════════════
# QUESTIONS
# ══════════════════════════════════════════════════════════════

QUESTIONS = [
    {
        "title": "椭圆方程与面积最值",
        "knowledge_point": "椭圆标准方程、韦达定理、均值不等式",
        "max_score": 12,
        "standard_answer": "(1) x^2/4 + y^2 = 1; (2) S_max = 1",
        "solution_steps": [
            "e = c/a = sqrt(3)/2, so c = sqrt(3)a/2",
            "b^2 = a^2 - c^2 = a^2/4",
            "Focal chord perpendicular to major axis has length 2b^2/a = 1",
            "Substitute b^2: 2(a^2/4)/a = a/2 = 1, so a = 2",
            "b^2 = 1, c = sqrt(3)",
            "Ellipse equation: x^2/4 + y^2 = 1",
            "For part (2), line x=0 through P(0,1) intersects ellipse at only one point, so line is not vertical",
            "Let line l: y = kx + 1, substitute into x^2/4 + y^2 = 1",
            "Get (1 + 4k^2)x^2 + 8kx = 0",
            "x_1 = 0, x_2 = -8k/(1 + 4k^2), so |x_1 - x_2| = 8|k|/(1 + 4k^2)",
            "Distance from O to line: d = 1/sqrt(k^2 + 1)",
            "|AB| = sqrt(1 + k^2) * 8|k|/(1 + 4k^2)",
            "S = (1/2)|AB|*d = 4|k|/(1 + 4k^2)",
            "By AM-GM: 1/|k| + 4|k| >= 2*sqrt(4) = 4, equality when 1/|k| = 4|k| i.e. k = +/-1/2",
            "S_max = 4/(4) = 1",
        ],
    },
    {
        "title": "抛物线焦点弦与垂直定点",
        "knowledge_point": "抛物线焦点、弦长公式、向量数量积",
        "max_score": 12,
        "standard_answer": "(1) |AB| = 5; (2) t = 4",
        "solution_steps": [
            "Parabola y^2 = 4x has focus F(1, 0)",
            "Part (1): Line through F with slope 2: y = 2(x - 1)",
            "Substitute into y^2 = 4x: 4(x-1)^2 = 4x",
            "Expand: x^2 - 2x + 1 = x, i.e. x^2 - 3x + 1 = 0",
            "By Vieta: x_1 + x_2 = 3, x_1*x_2 = 1",
            "|x_1 - x_2| = sqrt(9 - 4) = sqrt(5)",
            "|AB| = sqrt(1 + k^2) * |x_1 - x_2| = sqrt(5) * sqrt(5) = 5",
            "Part (2): Let line through T(t,0) be x = my + t (handles all slopes)",
            "Substitute into y^2 = 4x: y^2 - 4my - 4t = 0",
            "By Vieta: y_1 + y_2 = 4m, y_1*y_2 = -4t",
            "x_1*x_2 = (my_1 + t)(my_2 + t) = m^2*y_1*y_2 + mt(y_1 + y_2) + t^2",
            "= -4m^2*t + 4m^2*t + t^2 = t^2",
            "OA perpendicular to OB means: OA dot OB = x_1*x_2 + y_1*y_2 = 0",
            "t^2 + (-4t) = 0 => t^2 - 4t = 0 => t(t - 4) = 0",
            "Since t > 0 (T is on positive x-axis), t = 4",
        ],
    },
]

# ══════════════════════════════════════════════════════════════
# STUDENTS (8 students, varying ability levels)
# ══════════════════════════════════════════════════════════════

STUDENTS = [
    # ── 刘洋: excellent, perfect on both ──
    {"name": "刘洋", "answers": {
        1: (
            "(1) e=c/a=sqrt(3)/2, c=sqrt(3)a/2\n"
            "b^2=a^2-c^2=a^2/4\n"
            "通径=2b^2/a=2*(a^2/4)/a=a/2=1\n"
            "a=2, b^2=1\n"
            "椭圆方程: x^2/4+y^2=1\n\n"
            "(2) x=0时椭圆只有(0,1)一个交点, 故直线l斜率存在\n"
            "设l: y=kx+1, 代入x^2/4+y^2=1\n"
            "(1+4k^2)x^2+8kx=0\n"
            "x1=0, x2=-8k/(1+4k^2)\n"
            "|AB|=sqrt(1+k^2)*8|k|/(1+4k^2)\n"
            "d(O,l)=1/sqrt(k^2+1)\n"
            "S=(1/2)*|AB|*d=4|k|/(1+4k^2)\n"
            "分子分母同除|k|: S=4/(1/|k|+4|k|)\n"
            "由AM-GM: 1/|k|+4|k|>=2*sqrt(4)=4\n"
            "等号成立条件: 1/|k|=4|k|, k=+-1/2\n"
            "S_max=4/4=1"
        ),
        2: (
            "(1) y^2=4x焦点F(1,0)\n"
            "直线: y=2(x-1)\n"
            "代入: 4(x-1)^2=4x\n"
            "x^2-3x+1=0\n"
            "x1+x2=3, x1x2=1\n"
            "|AB|=sqrt(1+4)*sqrt(9-4)=sqrt(5)*sqrt(5)=5\n\n"
            "(2) 设l: x=my+t\n"
            "代入y^2=4x: y^2-4my-4t=0\n"
            "y1+y2=4m, y1y2=-4t\n"
            "x1x2=(my1+t)(my2+t)=m^2y1y2+mt(y1+y2)+t^2\n"
            "=-4m^2t+4m^2t+t^2=t^2\n"
            "OA*OB=x1x2+y1y2=t^2-4t=0\n"
            "t(t-4)=0, t>0, 故t=4"
        ),
    }},

    # ── 周婷: excellent, clean parametric method ──
    {"name": "周婷", "answers": {
        1: (
            "(1) e=sqrt(3)/2, c^2/a^2=3/4\n"
            "c^2=3a^2/4, b^2=a^2-c^2=a^2/4\n"
            "通径长=2b^2/a=2*a^2/(4a)=a/2\n"
            "a/2=1, a=2, b^2=1\n"
            "x^2/4+y^2=1\n\n"
            "(2) 设l: y=kx+1 (斜率不存在时x=0只交一点)\n"
            "代入: x^2/4+(kx+1)^2=1\n"
            "(1+4k^2)x^2+8kx=0\n"
            "x1=0, x2=-8k/(1+4k^2)\n"
            "S=(1/2)*|x1-x2|*sqrt(1+k^2)*1/sqrt(1+k^2)  -- 不对\n"
            "S=(1/2)*|AB|*d(O,l)\n"
            "|AB|=sqrt(1+k^2)*8|k|/(1+4k^2)\n"
            "d=1/sqrt(1+k^2)\n"
            "S=4|k|/(1+4k^2)=4/(1/|k|+4|k|)\n"
            "AM-GM>=4, S_max=1, k=+-1/2"
        ),
        2: (
            "(1) F(1,0), y=2(x-1)代入y^2=4x\n"
            "4(x^2-2x+1)=4x => x^2-3x+1=0\n"
            "x1+x2=3, x1x2=1\n"
            "|x1-x2|=sqrt(5)\n"
            "|AB|=sqrt(5)*sqrt(5)=5\n\n"
            "(2) 设l: x=my+2 (过T(2,0))\n"
            "y^2=4(my+2)=4my+8\n"
            "y^2-4my-8=0\n"
            "y1+y2=4m, y1y2=-8\n"
            "x1x2=(my1+2)(my2+2)=m^2y1y2+2m(y1+y2)+4\n"
            "=-8m^2+8m^2+4=4\n"
            "OA*OB=x1x2+y1y2=4+(-8)=-4!=0\n\n"
            "不对, 题目说T(t,0)不是T(2,0)\n"
            "重新来: 设l: x=my+t\n"
            "y^2-4my-4t=0\n"
            "y1y2=-4t\n"
            "x1x2=m^2(-4t)+mt(4m)+t^2=t^2\n"
            "OA*OB=t^2-4t=0 => t=4 (t>0)"
        ),
    }},

    # ── 马丽华: good method, clean parametric ──
    {"name": "马丽华", "answers": {
        1: (
            "(1) c/a=sqrt(3)/2 => c=sqrt(3)a/2\n"
            "b^2=a^2-3a^2/4=a^2/4\n"
            "2b^2/a=a/2=1 => a=2\n"
            "b^2=1\n"
            "C: x^2/4+y^2=1\n\n"
            "(2) 设l: x=t(y-1), 即x=ty-t\n"
            "代入: (ty-t)^2/4+y^2=1\n"
            "(t^2+4)y^2-2t^2y+(t^2-4)=0\n"
            "y1+y2=2t^2/(t^2+4), y1y2=(t^2-4)/(t^2+4)\n"
            "|y1-y2|^2=(2t^2/(t^2+4))^2-4(t^2-4)/(t^2+4)\n"
            "=[4t^4-4(t^2-4)(t^2+4)]/(t^2+4)^2\n"
            "=[4t^4-4t^4+64]/(t^2+4)^2\n"
            "=64/(t^2+4)^2\n"
            "|AB|=sqrt(1+t^2)*8/(t^2+4)\n"
            "d(O,l)=|t|/sqrt(1+t^2)\n"
            "S=(1/2)*sqrt(1+t^2)*8/(t^2+4)*|t|/sqrt(1+t^2)\n"
            "=4|t|/(t^2+4)\n"
            "AM-GM: t^2+4>=2*2*|t|=4|t|\n"
            "S_max=1, t=+-2, k=1/t=+-1/2"
        ),
        2: (
            "(1) F(1,0), l: y=2(x-1)\n"
            "y^2=4x => 4(x-1)^2=4x\n"
            "x^2-2x+1=x => x^2-3x+1=0\n"
            "x1+x2=3, x1x2=1\n"
            "|AB|=sqrt(1+4)*sqrt(9-4)=sqrt(5)*sqrt(5)=5\n\n"
            "(2) l: x=my+t\n"
            "y^2=4(my+t) => y^2-4my-4t=0\n"
            "y1+y2=4m, y1y2=-4t\n"
            "x1x2=(my1+t)(my2+t)=m^2(-4t)+mt*4m+t^2\n"
            "=-4m^2t+4m^2t+t^2=t^2\n"
            "OA dot OB=x1x2+y1y2=t^2-4t=0\n"
            "t(t-4)=0 => t=4"
        ),
    }},

    # ── 王芳: good process but one intermediate error ──
    {"name": "王芳", "answers": {
        1: (
            "(1) e=sqrt(3)/2 => c/a=sqrt(3)/2 => c^2=3a^2/4\n"
            "b^2=a^2-c^2=a^2/4\n"
            "2b^2/a=2*(a^2/4)/a=a/2=1\n"
            "a=2, b^2=1\n"
            "x^2/4+y^2=1\n\n"
            "(2) 设y=kx+1, 代入椭圆\n"
            "(1+4k^2)x^2+8kx=0\n"
            "x1=0, x2=-8k/(1+4k^2)\n"
            "|AB|^2=(1+k^2)(x2-x1)^2=(1+k^2)*64k^2/(1+4k^2)^2\n"
            "d=1/sqrt(1+k^2)\n"
            "S^2=(1/4)*|AB|^2*d^2\n"
            "=(1/4)*(1+k^2)*64k^2/(1+4k^2)^2/(1+k^2)\n"
            "=16k^2/(1+4k^2)^2\n"
            "S=4|k|/(1+4k^2)\n"
            "令u=|k|, f(u)=4u/(1+4u^2)\n"
            "f'(u)=4(1-4u^2)/(1+4u^2)^2=0 => u=1/2\n"
            "S_max=4*(1/2)/(1+1)=1"
        ),
        2: (
            "(1) F(1,0)\n"
            "y=2(x-1)代入y^2=4x\n"
            "4(x-1)^2=4x => x^2-3x+1=0\n"
            "|AB|=sqrt(1+4)*sqrt((x1+x2)^2-4x1x2)\n"
            "=sqrt(5)*sqrt(9-4)=sqrt(5)*sqrt(5)=5\n\n"
            "(2) 设y=k(x-t) -- 不对, 用x=my+t\n"
            "y^2=4(my+t) => y^2-4my-4t=0\n"
            "y1+y2=4m, y1y2=-4t\n"
            "x1x2=(my1+t)(my2+t)\n"
            "=m^2*y1y2+mt(y1+y2)+t^2\n"
            "=-4m^2t+4m^2t+t^2=t^2\n"
            "x1x2+y1y2=t^2-4t=0 => t=4"
        ),
    }},

    # ── 李雪: conceptual ok but algebra error ──
    {"name": "李雪", "answers": {
        1: (
            "(1) e=c/a=sqrt(3)/2\n"
            "c=sqrt(3)a/2, b^2=a^2-c^2=a^2/4\n"
            "通径2b^2/a=a/2=1, a=2, b^2=1\n"
            "x^2/4+y^2=1\n\n"
            "(2) y=kx+1代入x^2/4+y^2=1\n"
            "(1+4k^2)x^2+8kx=0\n"
            "delta=64k^2>0\n"
            "x1+x2=-8k/(1+4k^2), x1x2=0\n"
            "|AB|^2=(1+k^2)[(x1+x2)^2-4x1x2]\n"
            "=(1+k^2)*64k^2/(1+4k^2)^2 -- 这里算错了\n"
            "=(1+k^2)*32k^2/(1+4k^2)  -- 化简有误\n"
            "d=1/sqrt(1+k^2)\n"
            "S=(1/2)*sqrt((1+k^2)*32k^2/(1+4k^2))/sqrt(1+k^2)\n"
            "=(1/2)*sqrt(32k^2/(1+4k^2))\n"
            "=(1/2)*4*sqrt(2)*|k|/sqrt(1+4k^2)\n"
            "=2sqrt(2)|k|/sqrt(1+4k^2)\n"
            "当k=1/2时: S=2sqrt(2)*(1/2)/sqrt(2)=sqrt(2)/2=0.894\n"
            "S_max=sqrt(2)/2"
        ),
        2: (
            "(1) 焦点F(1,0), y=2(x-1)代入y^2=4x\n"
            "4x^2-8x+4=4x => 4x^2-12x+4=0 => x^2-3x+1=0\n"
            "x1+x2=3, x1x2=1\n"
            "|AB|=sqrt(1+k^2)*|x1-x2|\n"
            "|x1-x2|=sqrt(9-4)=sqrt(5)\n"
            "|AB|=sqrt(5)*sqrt(5)=5\n\n"
            "(2) x=my+t代入y^2=4x\n"
            "y^2-4my-4t=0\n"
            "y1+y2=4m, y1y2=-4t\n"
            "x1x2=(my1+t)(my2+t)\n"
            "=m^2y1y2+mt(y1+y2)+t^2\n"
            "=-4m^2t+4m^2t+t^2=t^2\n"
            "OA*OB=t^2+(-4t)=t^2-4t=0\n"
            "t=0(舍)或t=4\n"
            "故t=4"
        ),
    }},

    # ── 陈婷: Q1 correct part(1), Q2 part(1) correct but part(2) special case only ──
    {"name": "陈婷", "answers": {
        1: (
            "(1) e=c/a=sqrt(3)/2, c^2=3a^2/4, b^2=a^2/4\n"
            "通径=2b^2/a=a/2=1 => a=2, b^2=1\n"
            "C: x^2/4+y^2=1\n\n"
            "(2) 设y=kx+1\n"
            "代入: x^2+4(kx+1)^2=4\n"
            "(1+4k^2)x^2+8kx=0\n"
            "x1+x2=-8k/(1+4k^2), x1x2=0\n"
            "|x1-x2|=8|k|/(1+4k^2)\n"
            "S=(1/2)*|x1-x2|*sqrt(1+k^2)*d\n"
            "其中d=|0-0+1|/sqrt(k^2+1)=1/sqrt(k^2+1)\n"
            "S=(1/2)*8|k|/(1+4k^2)*sqrt(1+k^2)*1/sqrt(1+k^2)\n"
            "=4|k|/(1+4k^2)\n\n"
            "取k=1: S=4/5=0.8\n"
            "取k=1/2: S=2/2=1\n"
            "取k=2: S=8/17=0.47\n"
            "看起来k=1/2时最大, S_max=1"
        ),
        2: (
            "(1) y^2=4x, 2p=4, p=2, 焦点F(1,0)\n"
            "l: y=2(x-1)=2x-2\n"
            "代入y^2=4x: (2x-2)^2=4x\n"
            "4x^2-8x+4=4x => x^2-3x+1=0\n"
            "x1+x2=3, x1x2=1\n"
            "|AB|=sqrt(1+4)*sqrt(9-4)=sqrt(5)*sqrt(5)=5\n\n"
            "(2) OA*OB=0 => x1x2+y1y2=0\n"
            "设A(x1,y1), B(x2,y2)在y^2=4x上\n"
            "x1=y1^2/4, x2=y2^2/4\n"
            "x1x2+y1y2=y1^2y2^2/16+y1y2=0\n"
            "y1y2(y1y2+16)=0\n"
            "y1y2=-16\n"
            "设l: x=my+t, y^2-4my-4t=0\n"
            "y1y2=-4t=-16 => t=4\n"
            "所以t=4"
        ),
    }},

    # ── 赵雷: parametric method error in Q1, algebra error in Q2 ──
    {"name": "赵雷", "answers": {
        1: (
            "(1) e=sqrt(3)/2 => c/a=sqrt(3)/2\n"
            "c^2=3/4*a^2, b^2=a^2-c^2=a^2/4\n"
            "2b^2/a=1 => a=2, b^2=1\n"
            "x^2/4+y^2=1\n\n"
            "(2) 设l: x=t(y-1)\n"
            "代入: t^2(y-1)^2+4y^2=4\n"
            "t^2y^2-2t^2y+t^2+4y^2=4\n"
            "(t^2+4)y^2-8ty+(4t^2-4)=0  -- 展开有问题\n"
            "delta=64t^2-4(t^2+4)(4t^2-4)\n"
            "=64t^2-16t^4+16t^2-64t^2+64\n"
            "=-16t^4+16t^2+64\n"
            "当delta>0: t^2<(1+sqrt(17))/8\n"
            "y1+y2=8t/(t^2+4)\n"
            "|y1-y2|=sqrt(delta)/(t^2+4)\n"
            "|AB|=sqrt(1+t^2)*sqrt(delta)/(t^2+4)\n"
            "d=|t|/sqrt(1+t^2)\n"
            "S=(1/2)*|t|*sqrt(delta)/(t^2+4)^2\n"
            "太复杂了, 取t=1试:\n"
            "5y^2-8y=0 => y=0或y=8/5\n"
            "|AB|=sqrt(2)*8/5, d=1/sqrt(2)\n"
            "S=(1/2)*sqrt(2)*8/5*1/sqrt(2)=4/5=0.8\n"
            "S_max=0.8 (?)"
        ),
        2: (
            "(1) y^2=4x => F(1,0)\n"
            "y=2(x-1)代入: 4(x-1)^2=4x\n"
            "x^2-3x+1=0\n"
            "|AB|=sqrt(1+4)*sqrt(9-4)=sqrt(25)=5\n\n"
            "(2) 设l: y=k(x-t)\n"
            "代入y^2=4x: k^2(x-t)^2=4x\n"
            "k^2x^2-(2k^2t+4)x+k^2t^2=0\n"
            "x1+x2=(2k^2t+4)/k^2=2t+4/k^2\n"
            "x1x2=t^2\n"
            "y1y2=k^2(x1-t)(x2-t)=k^2[x1x2-t(x1+x2)+t^2]\n"
            "=k^2[t^2-t(2t+4/k^2)+t^2]\n"
            "=k^2[t^2-2t^2-4t/k^2+t^2]\n"
            "=k^2(-4t/k^2)=-4t  -- 这里好像不对\n"
            "OA*OB=x1x2+y1y2=t^2+4t=0  -- 应为t^2-4t\n"
            "t(t+4)=0 => t=-4(舍) 或 t=0(舍)\n"
            "?? 重新算: x1x2+y1y2=t^2+4t\n"
            "令t^2+4t=0, 无正解\n"
            "可能展开有误, 感觉t=4但推不出来"
        ),
    }},

    # ── 黄磊: formula confusion, cascading errors ──
    {"name": "黄磊", "answers": {
        1: (
            "(1) e=sqrt(3)/2\n"
            "c/a=sqrt(3)/2 => c^2=3a^2/4\n"
            "b^2=a^2-c^2=a^2/4\n"
            "通径=b^2/a=1  -- 记错公式, 应为2b^2/a\n"
            "b^2=a => a^2/4=a => a=4, b^2=4\n"
            "x^2/16+y^2/4=1\n\n"
            "(2) 设y=kx+1代入x^2/16+y^2/4=1\n"
            "(1+4k^2)x^2+16kx=0  -- 基于错误方程\n"
            "x1=0, x2=-16k/(1+4k^2)\n"
            "|AB|=sqrt(1+k^2)*16|k|/(1+4k^2)\n"
            "d=1/sqrt(1+k^2)\n"
            "S=8|k|/(1+4k^2)\n"
            "AM-GM: 1/|k|+4|k|>=4\n"
            "S_max=8/4=2"
        ),
        2: (
            "(1) F(1,0), y=2(x-1)\n"
            "y^2=4x: 4(x-1)^2=4x => x^2-3x+1=0\n"
            "x1+x2=3, x1x2=1\n"
            "|AB|=sqrt(5)*sqrt(9-4)=sqrt(5)*sqrt(5)=5\n\n"
            "(2) 设x=my+t\n"
            "y^2=4(my+t) => y^2-4my-4t=0\n"
            "y1+y2=4m, y1y2=-4t\n"
            "|AB|=sqrt(1+m^2)*sqrt((y1+y2)^2-4y1y2)\n"
            "=sqrt(1+m^2)*sqrt(16m^2+4)  -- 应为16m^2+16t\n"
            "OA*OB=x1x2+y1y2\n"
            "x1x2=(my1+t)(my2+t)=m^2y1y2+mt(y1+y2)+t^2\n"
            "=m^2(-4t)+mt(4m)+t^2=-4m^2t+4m^2t+t^2=t^2\n"
            "t^2-4t=0 => t=4\n"
            "但|AB|那步好像有问题..."
        ),
    }},

    # ── 吴倩: vector cross product error in Q1, parametric success in Q2(2) ──
    {"name": "吴倩", "answers": {
        1: (
            "(1) c/a=sqrt(3)/2, b^2=a^2-c^2=a^2/4\n"
            "2b^2/a=a/2=1 => a=2, b^2=1\n"
            "x^2/4+y^2=1\n\n"
            "(2) y=kx+1代入: (1+4k^2)x^2+8kx=0\n"
            "x1=0, x2=-8k/(1+4k^2)\n"
            "A(0,1), B(-8k/(1+4k^2), k*(-8k/(1+4k^2))+1)\n"
            "B的y坐标=(-8k^2+1+4k^2)/(1+4k^2)=(1-4k^2)/(1+4k^2)\n"
            "S=(1/2)|x1y2-x2y1|  -- 向量叉积公式\n"
            "=(1/2)|0*(1-4k^2)/(1+4k^2)-(-8k/(1+4k^2))*1|\n"
            "=(1/2)*8|k|/(1+4k^2)\n"
            "=4|k|/(1+4k^2)\n"
            "k=1/2: S=4*(1/2)/(1+1)=1\n"
            "S_max=1"
        ),
        2: (
            "(1) 用参数法: 设A(m^2,2m), B(n^2,2n)在y^2=4x上\n"
            "直线过F(1,0): (2m-0)/(m^2-1)=(2n-0)/(n^2-1)\n"
            "2m(n^2-1)=2n(m^2-1)\n"
            "mn^2-m=m^2n-n\n"
            "mn(n-m)+(n-m)=0\n"
            "(n-m)(mn+1)=0\n"
            "mn=-1\n\n"
            "|AB|=sqrt((m^2-n^2)^2+(2m-2n)^2)\n"
            "=|m-n|*sqrt((m+n)^2+4)\n"
            "(m-n)^2=(m+n)^2-4mn=(m+n)^2+4\n"
            "令m+n=s: |AB|=sqrt(s^2+4)*sqrt(s^2+4)=s^2+4\n"
            "|AB|=5 => s^2+4=5 => s^2=1 => s=+-1\n"
            "k=2/(m+n)=2/s=+-2\n"
            "取k=2, |AB|=1+4=5 ✓\n\n"
            "(2) 设A(a^2,2a), B(b^2,2b)\n"
            "l过T(t,0): ab=-t (同上推导)\n"
            "OA*OB=a^2b^2+4ab=0\n"
            "(ab)^2+4ab=0\n"
            "ab(ab+4)=0\n"
            "ab=-4\n"
            "t=-ab=4\n"
            "所以t=4"
        ),
    }},
]

# ══════════════════════════════════════════════════════════════
# TAGS (base tag library for conic sections)
# ══════════════════════════════════════════════════════════════

TAG_SEEDS = [
    # 正确类
    "韦达定理运用正确", "计算正确", "方法选择合理", "书写规范",
    "参数法运用得当", "均值不等式运用正确",
    # 椭圆相关
    "离心率公式运用正确", "通径公式记忆有误", "椭圆方程求解正确",
    # 面积相关
    "面积公式推导正确", "弦长公式遗漏sqrt(1+k^2)", "点到直线距离计算错误",
    "化简过程出错", "最值方法缺失(仅特值验证)",
    # 抛物线相关
    "焦点坐标正确", "弦长计算正确",
    "向量垂直条件转化正确", "向量垂直条件转化错误",
    # 通用错误
    "展开合并出错", "判别式计算错误", "韦达定理应用有误",
    "第二问未完成", "过程不完整", "方法混乱",
]


# ══════════════════════════════════════════════════════════════
# SEED FUNCTION
# ══════════════════════════════════════════════════════════════

def seed(force=False):
    init_db()
    db = SessionLocal()

    if db.query(Assignment).count() > 0:
        if not force:
            print("Database already has data. Use --force to wipe and re-seed.")
            db.close()
            return
        # Wipe everything
        print("Wiping existing data...")
        db.query(Submission).delete()
        db.query(Student).delete()
        db.query(Question).delete()
        db.query(Tag).delete()
        db.query(Assignment).delete()
        db.commit()

    # Create assignment
    assignment = Assignment(
        title="圆锥曲线大题",
        class_name="高三(2)班",
        date="2026-07-12",
    )
    db.add(assignment)
    db.flush()
    aid = assignment.id

    # Create questions
    for i, q_data in enumerate(QUESTIONS):
        q = Question(assignment_id=aid, order=i + 1, **q_data)
        db.add(q)
    db.flush()

    questions = db.query(Question).filter(
        Question.assignment_id == aid
    ).order_by(Question.order).all()

    # Create students + submissions
    for s_data in STUDENTS:
        student = Student(assignment_id=aid, name=s_data["name"])
        db.add(student)
        db.flush()

        for q in questions:
            ocr_text = s_data["answers"].get(q.order, "")
            sub = Submission(
                student_id=student.id,
                question_id=q.id,
                ocr_text=ocr_text,
            )
            db.add(sub)

    # Seed base tags
    for tag_name in TAG_SEEDS:
        t = Tag(assignment_id=aid, name=tag_name, source="base", use_count=0)
        db.add(t)

    db.commit()
    print(f"Seeded: 1 assignment, {len(QUESTIONS)} questions, "
          f"{len(STUDENTS)} students, {len(TAG_SEEDS)} tags")
    db.close()


if __name__ == "__main__":
    force = "--force" in sys.argv
    seed(force=force)
