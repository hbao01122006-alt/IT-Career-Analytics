"""Cac bieu do truc quan dung chung cho ung dung."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from core.preprocessing import FEATURES, GROUP_NAMES, CAREERS

SHORT_NAMES = ["Lập trình", "Web/CSDL", "AI/Data", "Mạng/Bảo mật"]
COLORS = ["#2563eb", "#0891b2", "#7c3aed", "#d97706"]


def group_bar(row):
    values = [float(row[g]) for g in FEATURES]
    fig = go.Figure(go.Bar(x=SHORT_NAMES, y=values, marker_color=COLORS,
                           text=[f"{x:.2f}" for x in values], textposition="outside",
                           cliponaxis=False, hovertemplate="%{x}: %{y:.2f}/10<extra></extra>"))
    fig.update_layout(title="Điểm trung bình theo nhóm", yaxis=dict(title="Điểm / 10", range=[0, 10], dtick=2),
                      xaxis_title=None, height=286, margin=dict(l=10,r=10,t=58,b=10), showlegend=False)
    return fig


def group_radar(row):
    values = [float(row[g]) for g in FEATURES]
    fig = go.Figure(go.Scatterpolar(r=values + [values[0]], theta=SHORT_NAMES + [SHORT_NAMES[0]],
                                    fill="toself", line=dict(color="#2563eb", width=3),
                                    fillcolor="rgba(37,99,235,0.20)", name="Điểm trung bình"))
    fig.update_layout(title="Điểm của bốn nhóm", polar=dict(radialaxis=dict(visible=True, range=[0,10], dtick=2)),
                      height=340, margin=dict(l=69,r=69,t=64,b=36), showlegend=False)
    return fig


def confusion_chart(matrix):
    fig = go.Figure(go.Heatmap(z=matrix, x=CAREERS, y=CAREERS, colorscale="Blues",
                               text=matrix, texttemplate="%{text}",
                               hovertemplate="Nhãn: %{y}<br>Dự đoán: %{x}<br>Số mẫu: %{z}<extra></extra>"))
    fig.update_layout(title="Ma trận nhầm lẫn", xaxis_title="Nhãn dự đoán", yaxis_title="Nhãn mô phỏng",
                      height=380, margin=dict(l=15,r=10,t=45,b=15))
    fig.update_yaxes(autorange="reversed")
    return fig


def correlation_chart(features):
    matrix = features[FEATURES].corr().round(2)
    fig = go.Figure(go.Heatmap(z=matrix.to_numpy(), x=SHORT_NAMES, y=SHORT_NAMES,
                               zmin=-1,zmax=1, colorscale="RdBu_r", text=matrix.to_numpy(),
                               texttemplate="%{text}", hovertemplate="%{y} / %{x}: %{z:.2f}<extra></extra>"))
    fig.update_layout(title="Tương quan giữa các nhóm năng lực", height=350,
                      margin=dict(l=10,r=10,t=50,b=10))
    fig.update_yaxes(autorange="reversed")
    return fig


def career_chart(result):
    counts = result["goi_y_mo_hinh"].value_counts().reindex(CAREERS, fill_value=0)
    fig = px.bar(x=counts.values, y=counts.index, orientation="h", text=counts.values, color=counts.index, color_discrete_map=dict(zip(CAREERS,COLORS)),
                 labels={"x":"Số sinh viên", "y":"Hướng nghề nghiệp"}, title="Phân bố gợi ý của mô hình")
    fig.update_layout(showlegend=False,height=330, margin=dict(l=10,r=10,t=50,b=10))
    return fig


def tree_figure(model,max_depth=2):
    t=model.tree_; fig=go.Figure(); coords=[]
    def visit(i,d,x,span,parent=None):
        y=-d
        if parent is not None:
            fig.add_trace(go.Scatter(x=[parent[0],x],y=[parent[1],y],mode='lines',line=dict(color='#94a3b8',width=1.5),hoverinfo='skip',showlegend=False))
        leaf=t.children_left[i]==t.children_right[i]
        label=f'Lá {i}<br>{model.classes_[t.value[i][0].argmax()]}' if leaf else f'{GROUP_NAMES[FEATURES[t.feature[i]]]}<br>≤ {t.threshold[i]:.3f}'
        if not leaf and d==max_depth: label+='<br>… (còn nhánh)'
        label+=f'<br>Gini={t.impurity[i]:.3f} · n={t.n_node_samples[i]}'
        coords.append((x,y,label,leaf))
        if not leaf and d<max_depth:
            visit(t.children_left[i],d+1,x-span/2,span/2,(x,y))
            visit(t.children_right[i],d+1,x+span/2,span/2,(x,y))
    visit(0,0,0,1)
    for x,y,label,leaf in coords:
        fig.add_annotation(x=x,y=y,text=label,showarrow=False,bgcolor='#e8f5ec' if leaf else '#eaf1ff',bordercolor='#94a3b8',borderwidth=1,borderpad=5,font=dict(color='#17253b',size=11))
    fig.update_layout(xaxis=dict(visible=False,range=[-1.15,1.15]),yaxis=dict(visible=False,range=[-max_depth-.6,.6]),height=380,margin=dict(t=15,b=15,l=5,r=5),showlegend=False)
    return fig
