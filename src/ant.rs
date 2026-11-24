use crate::{compute::is_oob, constants};
use pyo3::prelude::*;

#[pyclass(from_py_object)]
#[derive(Clone, Debug, PartialEq)]
pub enum AntState {
        SearchingForFood,
        SearchingForNest,
        MovingAwayFromFlag,
}

#[derive(FromPyObject, IntoPyObject, Clone, Debug, PartialEq)]
pub struct Ant {
        pub x: f64,
        pub y: f64,
        pub vx: f64,
        pub vy: f64,
        pub trail_conc: f64,
        pub wait_left: i32,
        pub wait_max: i32,
        pub flag: (f64, f64),
        pub flag_timer: i32,
        pub state: AntState,
}

//#[pymethods]
impl Ant {
        pub fn init_from(
                x: f64,
                y: f64,
                vx: f64,
                vy: f64,
                trail_conc: f64,
                wait_left: i32,
                wait_max: i32,
        ) -> Ant {
                Ant {
                        x: x,
                        y: y,
                        vx: vx,
                        vy: vy,
                        trail_conc: trail_conc,
                        wait_left: wait_left,
                        wait_max: wait_max,
                        flag: (-999.0, -999.0),
                        flag_timer: constants::FLAG_WAIT,
                        state: AntState::SearchingForFood,
                }
        }

        pub fn is_oob(&self) -> bool {
                return is_oob(self.x, self.y);
        }
        /*#[new]
        fn new(x: i32, y: i32) -> PyResult<Self> {
                return Ok(Ant { x, y });
        }

        fn draw(&self) -> PyResult<()> {
                Ok(())
        }*/
}
