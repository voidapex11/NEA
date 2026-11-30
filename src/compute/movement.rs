use crate::ant;
use crate::compute::is_oob;
use crate::compute::normalise;
use crate::compute::round_point;
use crate::wall;
use crate::constants;
use crate::compute::general::round_float;

use rayon::prelude::*;

use tracing::{trace,debug, error, event, info, instrument, warn, Level};
/*
fn main() {
    let mut points = Vec::new();
    let mut total = 0.0;
    for x in -3..=3 {
        for y in -3..=3 {
                let magnitude = <i32 as Into<f64>>::into(-x*x -y*y).exp();
                points.push([x as f64,y as f64,magnitude]);
                total+=magnitude;

        }
    }
    println!("{} {:?}",total,points);
    println!("end")
}*/

#[instrument(level = "trace")]
fn compute_pathing_sample_magnitude(x:f64,y:f64) -> f64 {
        (-x.powi(2)-y.powi(2)).exp()
}

#[instrument(level = "debug")]
fn get_samples(ant: &ant::Ant) -> Vec<(f64,f64)> {
        // get all int points -3<=x<=3 -3<=y<=3
        (-3..=3).par_bridge()
        .map(|x|
                (-3..=3).par_bridge()
                .map_with(x,|x,y| (*x,y))
        ).flatten()
        
        // map into actual value
        .map(|(int_x,int_y)| (
                        int_x as f64 +ant.x,
                        int_y as f64 + ant.y
                ))
        
        // process out of bounds values
        .filter(
                |(x,y)|
                !is_oob(*x, *y)
        )
        
        // get result
        .collect()
}

#[instrument(skip(old), level = "trace")]
fn load_sample(
        x:f64,
        y:f64,
        old: &[[f64; constants::DIMENTIONS[0] as usize];
                constants::DIMENTIONS[1] as usize]
) -> f64 {
        let (x_cord,y_cord) = round_point(x,y);
        old[x_cord][y_cord]
}

fn decide_ant_direction(ant: &ant::Ant, points: Vec<(f64,f64,f64)>) -> (f64,f64) {
        let (s_x, s_y) = points.par_iter()
        .cloned()
        .map(|(x,y,magnitude)| {
                (x,y,magnitude*compute_pathing_sample_magnitude(x, y))
        })
        .map(|(x,y,magnitude)|
        (x*magnitude,y*magnitude))
        .reduce(
                || (0.0,0.0),
                |a,b|
                (a.0+b.0,a.1+b.1));
        let (v_x,v_y) = normalise(s_x,s_y);

        if !v_x.is_normal() && !v_y.is_normal() {
                warn!("problem with v_x and v_y {:?} {} {}",ant,v_x,v_y)
        }

        if !constants::ANT_MOMENTUM {
                return (v_x,v_y);
        }
        ((ant.vx*constants::MOMENTUM_FACTOR + v_x)/(constants::MOMENTUM_FACTOR+1.0),
        (ant.vy*constants::MOMENTUM_FACTOR + v_y)/(constants::MOMENTUM_FACTOR+1.0)
        )
}

#[instrument(skip(old), level = "debug")]
pub fn compute_ant_directions(
        mut ants: Vec<ant::Ant>,
        old: [[f64; constants::DIMENTIONS[0] as usize];
                constants::DIMENTIONS[1] as usize],
) -> Vec<ant::Ant> {
        let (ants_to_path,ants_to_pass):(Vec<ant::Ant>,Vec<ant::Ant>) =ants
        .par_iter()
        .cloned()
        .partition(
                |ant|
                ant.wait_left <= 0
        );
        
        let pathed_ants: Vec<ant::Ant> = ants_to_path.par_iter()
        .cloned()
        .map(|mut ant| {
                let direction_points = get_samples(&ant).par_iter()
                .map(|(x,y)|(x,y,load_sample(*x, *y, &old)))
                .map_with(&ant,|ant,(x,y,magnitude)| {
                        (x-ant.x,y-ant.y,magnitude)
                }).collect();
                let (vx,vy) = decide_ant_direction(&ant, direction_points);

                ant.vx = vx;
                ant.vx = vy;
                trace!("{:?}", ant);
                ant
        })
        .collect();
        // get samples
        // load actual values for each sample
        // get sum of actual magnitudes
        // do trig
        

        ants_to_pass.par_iter()
        .cloned()
        .map(|mut ant|
                {
                        ant.wait_left -= 1;
                        ant
                }
        )
        .chain(
                pathed_ants.par_iter()
                .cloned()
                .map(|mut ant| {
                        ant.wait_left = ant.wait_max;
                        ant
                })
        )
        .collect()
}

#[cfg(test)]
mod tests {
        use super::*;

        #[test]
        fn test_simple_atract_horisontal() {
                let ant = ant::Ant::init_from(
                        10.0, 10.0, 1.0, 0.0, 1.0, 0, 5);
                let points = vec![(0.0,1.0,1.0)];
                let (vx,vy) =decide_ant_direction(&ant, points);
                assert_eq!(round_float(vx),0.0);
                assert_eq!(vy,1.0)
        }
        #[test]
        fn test_simple_fear_horisontal_2() {
                let ant = ant::Ant::init_from(
                        10.0, 10.0, 1.0, 0.0, 1.0, 0, 5);
                let points = vec![(0.0,1.0,-1.0)];
                let (vx,vy) =decide_ant_direction(&ant, points);
                assert_eq!(round_float(vx),0.0);
                assert_eq!(vy,-1.0)
        }

        #[test]
        fn test_diagonal() {
                let ant = ant::Ant::init_from(
                        10.0, 10.0, 1.0, 0.0, 1.0, 0, 5);
                let points = vec![(1.0,1.0,1.0)];
                let (vx,vy) =decide_ant_direction(&ant, points);
                assert_eq!(round_float(vx),round_float(f64::sqrt(1.0/2.0)));
                assert_eq!(round_float(vy),round_float(f64::sqrt(1.0/2.0)))
        }

        #[test]
        fn test_sens_overload() {
                let ant = ant::Ant::init_from(
                        10.0, 10.0, 0.0, 1.0, 1.0, 0, 5);
                let mut points = Vec::new();
                let target_x = 2;
                let target_y = 1;
                for x in -5..=5 {
                        for y in -5..=5 {
                                if x!=target_x && y!=target_y {
                                        points.push((x as f64,y as f64,-1.0));
                                }
                        }
                }
                points.push((target_x as f64,target_y as f64,2.0_f64.powi(30)));
                let (vx,vy) = dbg!(decide_ant_direction(&ant, points));
                let angle = (target_y as f64/target_x as f64).atan();
                assert_eq!(round_float(vx),round_float(angle.cos()));
                assert_eq!(round_float(vy),round_float(angle.sin()));
        }
}