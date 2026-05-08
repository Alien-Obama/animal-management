from __future__ import annotations

from datetime import datetime
from typing import Optional

import streamlit as st
from pydantic import ValidationError

from src.db import create_animal, delete_animal, get_animal, list_animals, seed_if_empty, update_animal
from src.models import AnimalCreate, AnimalUpdate, Sex, Species
from src.ui import card_close, card_open, inject_global_css


st.set_page_config(page_title="Farmhouse Animal Manager", page_icon="🐾", layout="wide")
inject_global_css()


def fmt_dt(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M")


def species_options() -> list[Species]:
    return list(Species)


def sex_options() -> list[Sex]:
    return list(Sex)


def animal_form(
    *,
    title: str,
    submit_label: str,
    initial: Optional[dict] = None,
    disable_species: bool = False,
    form_key: str = "animal_form",
) -> Optional[dict]:
    if initial is None:
        initial = {}

    st.subheader(title)
    with st.form(key=form_key, border=False):
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            name = st.text_input("Name *", value=initial.get("name", ""), placeholder="e.g., Lakshmi")
        with col2:
            species = st.selectbox(
                "Species *",
                options=species_options(),
                index=species_options().index(initial.get("species", Species.COW))
                if initial.get("species", None) in species_options()
                else 0,
                disabled=disable_species,
            )
        with col3:
            sex = st.selectbox(
                "Sex",
                options=sex_options(),
                index=sex_options().index(initial.get("sex", Sex.UNKNOWN))
                if initial.get("sex", None) in sex_options()
                else sex_options().index(Sex.UNKNOWN),
            )

        col4, col5, col6 = st.columns([1, 1, 1])
        with col4:
            set_age = st.checkbox("Set age", value=initial.get("age_months") is not None)
            age_value = int(initial.get("age_months", 0) or 0)
            age_months_num = st.number_input("Age (months)", min_value=0, max_value=600, value=age_value, step=1)
            age_months = int(age_months_num) if set_age else None
        with col5:
            tag_id = st.text_input("Tag ID", value=initial.get("tag_id", "") or "", placeholder="e.g., COW-001")
            tag_id = tag_id.strip() or None
        with col6:
            color = st.text_input("Color", value=initial.get("color", "") or "", placeholder="e.g., Brown")
            color = color.strip() or None

        is_tamed = st.toggle("Tamed", value=bool(initial.get("is_tamed", True)))
        notes = st.text_area("Notes", value=initial.get("notes", "") or "", placeholder="Any special notes…")
        notes = notes.strip() or None

        submitted = st.form_submit_button(submit_label, type="primary", use_container_width=True)
        if not submitted:
            return None

    return {
        "name": name.strip(),
        "species": species,
        "sex": sex,
        "age_months": age_months,
        "tag_id": tag_id,
        "color": color,
        "is_tamed": is_tamed,
        "notes": notes,
    }


def page_dashboard() -> None:
    st.title("Farmhouse Animal Manager")
    st.caption("A smooth, responsive CRUD app to manage your tamed animals.")

    seed_if_empty()
    animals = list_animals()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total animals", len(animals))
    with c2:
        st.metric("Species", len(set(a.species for a in animals)))
    with c3:
        st.metric("With tags", sum(1 for a in animals if a.tag_id))
    with c4:
        st.metric("Tamed", sum(1 for a in animals if a.is_tamed))

    st.divider()
    st.subheader("Quick actions")
    st.write("Use the navigation tabs above to add, edit, and manage animals.")


def page_list() -> None:
    st.title("Animals")

    seed_if_empty()

    with st.container():
        c1, c2, c3, c4 = st.columns([2.2, 1.2, 1.1, 1.1])
        with c1:
            q = st.text_input("Search", placeholder="Name or Tag ID…", label_visibility="collapsed")
        with c2:
            species_filter = st.selectbox("Species", options=["ALL"] + [s.value for s in Species], index=0)
        with c3:
            view = st.segmented_control("View", options=["Cards", "Table"], default="Cards")
            view = view or "Cards"
        with c4:
            if st.button("Add new", type="primary", use_container_width=True):
                st.session_state["selected_id"] = None
                st.rerun()

    species = None if species_filter == "ALL" else Species(species_filter)
    animals = list_animals(q=q, species=species)
    st.caption(f"**{len(animals)}** animals")

    if not animals:
        card_open()
        st.markdown("### No animals found")
        st.markdown('<div class="fm-muted">Try clearing filters or add your first animal.</div>', unsafe_allow_html=True)
        card_close()
        return

    if view == "Table":
        import pandas as pd

        rows = [
            {
                "ID": a.id,
                "Name": a.name,
                "Species": a.species.value,
                "Sex": a.sex.value if a.sex else "",
                "Age (months)": a.age_months if a.age_months is not None else "",
                "Tag": a.tag_id or "",
                "Color": a.color or "",
                "Tamed": "Yes" if a.is_tamed else "No",
                "Updated": fmt_dt(a.updated_at),
            }
            for a in animals
        ]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        st.caption("Tip: Use the Cards view for quick edit/delete actions.")
        return

    # Cards view
    st.markdown('<div class="fm-grid">', unsafe_allow_html=True)
    for a in animals:
        st.markdown('<div class="fm-col-12 fm-col-6">', unsafe_allow_html=True)
        card_open()
        st.markdown(f'<div class="fm-title">{a.name}</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="fm-muted"><span class="fm-chip">{a.species.value}</span> '
            f'&nbsp;·&nbsp; Tag: <b>{a.tag_id or "—"}</b> '
            f'&nbsp;·&nbsp; Updated: <b>{fmt_dt(a.updated_at)}</b></div>',
            unsafe_allow_html=True,
        )

        c1, c2, c3 = st.columns([1, 1, 1])
        with c1:
            st.write(f"**Sex:** {a.sex.value if a.sex else '—'}")
            st.write(f"**Color:** {a.color or '—'}")
        with c2:
            st.write(f"**Age:** {a.age_months if a.age_months is not None else '—'} months")
            st.write(f"**Tamed:** {'Yes' if a.is_tamed else 'No'}")
        with c3:
            if st.button("View / Edit", key=f"edit-{a.id}", use_container_width=True):
                st.session_state["selected_id"] = a.id
                st.session_state["page"] = "Edit"
                st.rerun()
            if st.button("Delete", key=f"del-{a.id}", use_container_width=True):
                st.session_state["selected_id"] = a.id
                st.session_state["page"] = "Delete"
                st.rerun()

        if a.notes:
            st.markdown(f"**Notes:** {a.notes}")
        card_close()
        st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


def page_add() -> None:
    st.title("Add animal")
    seed_if_empty()

    card_open()
    payload = animal_form(title="Animal details", submit_label="Create animal", form_key="create_animal")
    card_close()

    if payload is None:
        return

    try:
        created = create_animal(AnimalCreate(**payload))
    except ValidationError as e:
        st.error("Please fix the form errors.")
        st.exception(e)
        return
    except ValueError as e:
        st.error(str(e))
        return
    except Exception as e:  # noqa: BLE001
        st.error("Failed to create animal.")
        st.exception(e)
        return

    st.success(f"Created: {created.name} ({created.species.value})")
    st.session_state["page"] = "Animals"
    st.rerun()


def page_edit() -> None:
    st.title("View / edit")
    seed_if_empty()

    animal_id = st.session_state.get("selected_id", None)
    if animal_id is None:
        st.info("Select an animal from the Animals tab to edit, or create a new one in Add / Edit.")
        return

    animal = get_animal(int(animal_id))
    if animal is None:
        st.error("Animal not found.")
        st.session_state["page"] = "Animals"
        return

    card_open()
    st.markdown(f"### {animal.name}")
    st.markdown(f'<div class="fm-muted">ID: <b>{animal.id}</b> · Created: <b>{fmt_dt(animal.created_at)}</b></div>', unsafe_allow_html=True)
    st.divider()

    payload = animal_form(
        title="Edit details",
        submit_label="Save changes",
        form_key=f"edit_animal_{animal.id}",
        initial={
            "name": animal.name,
            "species": animal.species,
            "sex": animal.sex or Sex.UNKNOWN,
            "age_months": animal.age_months,
            "tag_id": animal.tag_id,
            "color": animal.color,
            "is_tamed": animal.is_tamed,
            "notes": animal.notes,
        },
    )
    card_close()

    if payload is None:
        return

    try:
        updated = update_animal(animal.id, AnimalUpdate(**payload))
    except ValidationError as e:
        st.error("Please fix the form errors.")
        st.exception(e)
        return
    except ValueError as e:
        st.error(str(e))
        return
    except Exception as e:  # noqa: BLE001
        st.error("Failed to update animal.")
        st.exception(e)
        return

    if updated is None:
        st.error("Animal not found.")
        return

    st.success("Saved changes.")
    st.session_state["selected_id"] = None
    st.rerun()


def page_delete() -> None:
    st.title("Delete animal")
    seed_if_empty()

    animal_id = st.session_state.get("selected_id", None)
    if animal_id is None:
        st.info("Select an animal from the Animals tab first.")
        return

    animal = get_animal(int(animal_id))
    if animal is None:
        st.error("Animal not found.")
        return

    card_open()
    st.markdown(f"### Delete {animal.name}?")
    st.markdown(
        f'<div class="fm-muted">This can’t be undone. ID <b>{animal.id}</b> · Species <b>{animal.species.value}</b></div>',
        unsafe_allow_html=True,
    )
    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Cancel", use_container_width=True):
            st.session_state["selected_id"] = None
            st.rerun()
    with c2:
        if st.button("Yes, delete", type="primary", use_container_width=True):
            ok = delete_animal(animal.id)
            card_close()
            if ok:
                st.success("Deleted.")
            else:
                st.error("Delete failed.")
            st.session_state["selected_id"] = None
            st.rerun()
    card_close()


def main() -> None:
    seed_if_empty()
    st.markdown("## Farmhouse Animal Manager")
    st.markdown('<div class="fm-muted">Black × tomato theme · Smooth CRUD</div>', unsafe_allow_html=True)
    st.divider()

    tab_dashboard, tab_animals, tab_add_edit, tab_delete = st.tabs(["Dashboard", "Animals", "Add / Edit", "Delete"])

    with tab_dashboard:
        page_dashboard()

    with tab_animals:
        page_list()
        st.caption("Tip: click **View / Edit** or **Delete** on a card, then use the tabs above.")

    with tab_add_edit:
        if st.session_state.get("selected_id") is None:
            page_add()
        else:
            page_edit()

    with tab_delete:
        page_delete()


if __name__ == "__main__":
    main()

